import os
import time
import httpx
import msal
from dotenv import load_dotenv
from starlette.concurrency import run_in_threadpool

load_dotenv()

TENANT_ID = os.getenv("AZURE_TENANT_ID")
CLIENT_ID = os.getenv("AZURE_CLIENT_ID")
CLIENT_SECRET = os.getenv("AZURE_CLIENT_SECRET")
DRIVE_ID = os.getenv("SHAREPOINT_DRIVE_ID")

GRAPH_URL = "https://graph.microsoft.com/v1.0"

# Create the MSAL app ONCE at module level so its internal token cache
# is actually reused across calls, instead of a fresh empty cache every time.
_msal_app = msal.ConfidentialClientApplication(
    CLIENT_ID,
    authority=f"https://login.microsoftonline.com/{TENANT_ID}",
    client_credential=CLIENT_SECRET,
)

# Quick local cache so we don't even need to call into MSAL when we already
# know the token is valid.
_token_cache = {"token": None, "expires_at": 0}

class SharePointFileNotFound(Exception):
    """Raised when a SharePoint item ID no longer resolves to a file (deleted/moved)."""
    pass


def get_access_token() -> str:
    """
    Sync, blocking call (real network call to Azure AD on cache miss).
    Always call this via run_in_threadpool from async code so it doesn't
    block the event loop.
    """
    if _token_cache["token"] and time.time() < _token_cache["expires_at"] - 60:
        return _token_cache["token"]

    result = _msal_app.acquire_token_for_client(
        scopes=["https://graph.microsoft.com/.default"]
    )
    if "access_token" not in result:
        raise Exception(f"Could not get token: {result.get('error_description')}")

    _token_cache["token"] = result["access_token"]
    _token_cache["expires_at"] = time.time() + result.get("expires_in", 3600)
    return result["access_token"]


async def upload_to_pending(filename: str, file_bytes: bytes) -> str:
    """Upload original (unattested) MTC to the pending folder. Returns SharePoint file ID."""
    token = await run_in_threadpool(get_access_token)
    async with httpx.AsyncClient() as client:
        resp = await client.put(
            f"{GRAPH_URL}/drives/{DRIVE_ID}/root:/pending/{filename}:/content",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/pdf"},
            content=file_bytes,
        )
        resp.raise_for_status()
        return resp.json()["id"]


async def upload_to_attested(filename: str, file_bytes: bytes) -> str:
    token = await run_in_threadpool(get_access_token)
    async with httpx.AsyncClient() as client:
        resp = await client.put(
            f"{GRAPH_URL}/drives/{DRIVE_ID}/root:/attested/{filename}:/content",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/pdf"},
            content=file_bytes,
        )
        if resp.status_code >= 400:
            print(f"SharePoint upload failed — status {resp.status_code}, body: {resp.text}")
        resp.raise_for_status()
        return resp.json()["id"]


async def download_file(file_id: str) -> bytes:
    """Download a file's raw bytes by its SharePoint file ID."""
    token = await run_in_threadpool(get_access_token)
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{GRAPH_URL}/drives/{DRIVE_ID}/items/{file_id}/content",
            headers={"Authorization": f"Bearer {token}"},
            follow_redirects=True,
        )
        if resp.status_code == 404:
            raise SharePointFileNotFound(f"SharePoint item {file_id} not found")
        resp.raise_for_status()
        return resp.content


async def list_pending_files() -> list[dict]:
    """List PDF files currently in the pending folder."""
    token = await run_in_threadpool(get_access_token)
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            f"{GRAPH_URL}/drives/{DRIVE_ID}/root:/pending:/children",
            headers={"Authorization": f"Bearer {token}"},
        )
        resp.raise_for_status()
        items = resp.json().get("value", [])
        return [
            {"name": i["name"], "id": i["id"], "size": i.get("size")}
            for i in items if i["name"].lower().endswith(".pdf")
        ]


async def delete_file(file_id: str):
    """Delete a file by its SharePoint file ID (e.g. cleanup pending after attestation)."""
    token = await run_in_threadpool(get_access_token)
    async with httpx.AsyncClient() as client:
        resp = await client.delete(
            f"{GRAPH_URL}/drives/{DRIVE_ID}/items/{file_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        resp.raise_for_status()