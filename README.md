## Verification Flow

1. Admin uploads MTC (PDF document)
2. Backend generates UUID
3. Verification URL is created
4. DataMatrix code is generated from verification URL
5. Footer is stamped onto PDF
6. Attested PDF is stored
7. Public verification page displays document details

---

# Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
````

## Activate Virtual Environment

### Windows

```bash
venv\Scripts\activate
```

### Linux / Mac

```bash
source venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Run Backend Server

```bash
uvicorn app.main:app --reload
```

---

# Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

---

# Environment Variables

Create a `.env` file inside the `backend/` folder.

```env
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=mtc_verification
SECRET_KEY=your_secret_key
```

> Note: Fill in your PostgreSQL password in `DB_PASSWORD` and provide a secure value for `SECRET_KEY`
