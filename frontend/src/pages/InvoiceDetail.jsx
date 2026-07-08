// InvoiceDetail.jsx
import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import API from '../api'

export default function InvoiceDetail() {
  const { invoiceId } = useParams()
  const navigate = useNavigate()

  const [invoice, setInvoice] = useState(null)
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchInvoice()
  }, [invoiceId])

  async function fetchInvoice() {
    try {
      const res = await API.get(`/invoice/${invoiceId}`)
      setInvoice(res.data)
    } catch (err) {
      if (err.response?.status === 401) navigate('/login')
      else if (err.response?.status === 404) setError('Invoice not found.')
    } finally {
      setLoading(false)
    }
  }

  async function handleUploadMTC(e) {
    const file = e.target.files[0]
    if (!file) return

    if (file.type !== 'application/pdf') {
      alert('Only PDF files are allowed.')
      e.target.value = ''
      return
    }

    setUploading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      await API.post(`/mtc/invoice/${invoiceId}`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      await fetchInvoice() // refresh MTC cards
    } catch (err) {
      if (err.response?.status === 401) navigate('/login')
      else alert(err.response?.data?.detail || 'Upload failed.')
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }


  async function handleViewAttested(mtcId) {
    let url = null;
    try {
      const res = await API.get(`/mtc/${mtcId}/attested-file`, {
        responseType: 'blob'
      });

      // 1. Enforce safety check on the content type
      const contentType = res.headers['content-type'] || res.data.type;
      if (contentType && !contentType.includes('application/pdf')) {
        throw new Error('INVALID_FILE_TYPE');
      }

      // 2. Create and open the URL safely
      url = URL.createObjectURL(res.data);
      window.open(url, '_blank');

    } catch (err) {
      const status = err.response?.status;

      if (status === 401) {
        navigate('/login');
      } else if (status === 410) {
        alert('Endorsed file is missing from SharePoint.');
      } else if (err.message === 'INVALID_FILE_TYPE') {
        alert('Security Error: Received an invalid file format.');
      } else {
        alert('Failed to load endorsed PDF.');
      }
    } finally {
      // Release the temporary Blob URL after giving the browser time
      // to load the PDF. This prevents unnecessary memory usage.
      if (url) {
        setTimeout(() => URL.revokeObjectURL(url), 5000);
      }
    }
  }


  function mtcLabel(mtc, index) {
    return mtc.id
  }

  if (loading) return <p style={styles.message}>Loading...</p>
  if (error) return <p style={styles.message}>{error}</p>
  if (!invoice) return null

  return (
    <div style={styles.container}>

      {/* Header */}
      <div style={styles.header}>
        <button style={styles.backBtn} onClick={() => navigate('/invoices')}>
          ← Back
        </button>
        <h1 style={styles.title}>
          Invoice {invoice.invoice_no} — {invoice.customer_name}
        </h1>
        <div />
      </div>

      <div style={styles.content}>

        {/* Invoice summary strip */}
        <div style={styles.summaryCard}>
          <div style={styles.summaryItem}>
            <span style={styles.summaryLabel}>PO No</span>
            <span style={styles.summaryValue}>{invoice.customer_po_no || '—'}</span>
          </div>
          <div style={styles.summaryItem}>
            <span style={styles.summaryLabel}>Invoice Date</span>
            <span style={styles.summaryValue}>
              {invoice.invoice_date ? new Date(invoice.invoice_date).toLocaleDateString() : '—'}
            </span>
          </div>
          <div style={styles.summaryItem}>
            <span style={styles.summaryLabel}>PO Date</span>
            <span style={styles.summaryValue}>
              {invoice.customer_po_date ? new Date(invoice.customer_po_date).toLocaleDateString() : '—'}
            </span>
          </div>
        </div>

        {/* MTC cards section */}
        <div style={styles.sectionHeader}>
          <h2 style={styles.sectionTitle}>MTCs</h2>

          <input
            type="file"
            id="mtcUpload"
            accept="application/pdf"
            style={{ display: 'none' }}
            onChange={handleUploadMTC}
          />
          <button
            style={styles.uploadBtn}
            onClick={() => document.getElementById('mtcUpload').click()}
            disabled={uploading}
          >
            {uploading ? 'Uploading...' : '+ Upload MTC'}
          </button>
        </div>

        {/* {invoice.mtcs?.length === 0 ? (
          <p style={styles.emptyMessage}>No MTCs uploaded yet for this invoice.</p>
        ) : (
          <div style={styles.cardGrid}>
            {invoice.mtcs?.map((mtc, index) => (
              <div key={mtc.id} style={styles.mtcCard}>
                <div style={styles.cardTop}>
                  <span style={styles.mtcNumber}>{mtcLabel(mtc, index)}</span>
                  <span
                    style={
                      mtc.status?.toLowerCase() === 'attested'
                        ? styles.badgeAttested
                        : styles.badgePending
                    }
                  >
                    {mtc.status}
                  </span>
                </div>

                <p style={styles.cardDate}>
                  Uploaded {new Date(mtc.uploaded_at).toLocaleDateString()}
                </p>

                {mtc.status?.toLowerCase() === 'attested'? (
                  <div style={styles.cardActions}>
                    <a
                      href={`http://localhost:8000/mtc/${mtc.id}/attested-file`}
                      target="_blank"
                      rel="noreferrer"
                      style={styles.downloadBtn}
                    >
                      Download Attested PDF
                    </a>
                    <a
                      href={`http://localhost:8000/verify/${mtc.verification_uuid}`}
                      target="_blank"
                      rel="noreferrer"
                      style={styles.verifyLink}
                    >
                      View Verify Page
                    </a>
                  </div>
                ) : (
                  <button
                    style={styles.itemsBtn}
                    onClick={() => navigate(`/mtc/${mtc.id}`)}
                  >
                    Upload Items
                  </button>
                )}
                {mtc.status?.toLowerCase() !== 'Attested' && (
                <button
                    style={styles.itemsBtn}
                    onClick={() => navigate(`/mtc/${mtc.id}`)}
                >
                    Upload Items
                </button>
                )}
              </div>
            ))}
          </div>
        )} */}
        {invoice.mtcs?.length === 0 ? (
          <p style={styles.emptyMessage}>No MTCs uploaded yet for this invoice.</p>
        ) : (
          <table style={styles.mtcTable}>
            <thead>
              <tr>
                <th style={styles.th}>MTC ID</th>
                <th style={styles.th}>Filename</th>
                <th style={styles.th}>Status</th>
                <th style={styles.th}>Uploaded</th>
                <th style={styles.th}></th>
              </tr>
            </thead>
            <tbody>
              {invoice.mtcs?.map((mtc, index) => (
                <tr key={mtc.id}>
                  <td style={styles.td}>{mtcLabel(mtc, index)}</td>
                  <td style={styles.td}>{mtc.original_filename || '—'}</td>
                  <td style={styles.td}>
                    <span
                      style={
                        mtc.status?.toLowerCase() === 'attested'
                          ? styles.badgeAttested
                          : styles.badgePending
                      }
                    >
                      {mtc.status?.toLowerCase() === 'attested' ? 'Endorsed' : mtc.status}
                    </span>
                  </td>
                  <td style={styles.td}>
                    {new Date(mtc.uploaded_at).toLocaleDateString()}
                  </td>
                  {/* <td style={styles.td}>
                    <div style={styles.rowActions}>
                      <button
                        style={{
                          ...styles.viewBtn,
                          opacity: mtc.status?.toLowerCase() === 'attested' ? 0.5 : 1,
                          cursor: mtc.status?.toLowerCase() === 'attested' ? 'not-allowed' : 'pointer'
                        }}
                        onClick={() => navigate(`/mtc/${mtc.id}`)}
                        disabled={mtc.status?.toLowerCase() === 'attested'}
                      >
                        Attest
                      </button>
                    </div>
                  </td> */}
                  <td style={styles.td}>
                    <div style={styles.rowActions}>
                      {mtc.status?.toLowerCase() === 'attested' ? (
                        <button
                          style={styles.viewBtn}
                          onClick={() => handleViewAttested(mtc.id)}
                        >
                          View Endorsement
                        </button>
                      ) : (
                        <button
                          style={styles.itemsBtn}
                          onClick={() => navigate(`/mtc/${mtc.id}`)}
                          disabled={mtc.status?.toLowerCase() === 'attested'}
                        >
                          Endorse
                        </button>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}

const styles = {
  container: {
    minHeight: '100vh',
    background: '#f5f5f5'
  },
  header: {
    background: '#fff',
    padding: '16px 32px',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  backBtn: {
    padding: '8px 16px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    background: '#fff',
    cursor: 'pointer',
    fontSize: '14px',
    color: '#555'
  },
  title: {
    fontSize: '17px',
    fontWeight: '600',
    color: '#1a1a1a'
  },
  content: {
    maxWidth: '1000px',
    margin: '40px auto',
    padding: '0 20px'
  },
  summaryCard: {
    background: '#fff',
    borderRadius: '12px',
    padding: '20px 24px',
    boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
    display: 'flex',
    gap: '40px',
    marginBottom: '28px'
  },
  summaryItem: {
    display: 'flex',
    flexDirection: 'column',
    gap: '4px'
  },
  summaryLabel: {
    fontSize: '11px',
    color: '#999',
    textTransform: 'uppercase',
    fontWeight: '600'
  },
  summaryValue: {
    fontSize: '14px',
    color: '#1a1a1a',
    fontWeight: '500'
  },
  sectionHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '16px'
  },
  sectionTitle: {
    fontSize: '18px',
    fontWeight: '600',
    color: '#1a1a1a'
  },
  uploadBtn: {
    padding: '9px 18px',
    borderRadius: '8px',
    border: 'none',
    background: '#16a34a',
    color: '#fff',
    fontSize: '14px',
    fontWeight: '600',
    cursor: 'pointer'
  },
  emptyMessage: {
    color: '#888',
    textAlign: 'center',
    padding: '40px 0',
    background: '#fff',
    borderRadius: '12px'
  },
  cardGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(260px, 1fr))',
    gap: '16px'
  },
  mtcCard: {
    background: '#fff',
    borderRadius: '12px',
    padding: '18px',
    boxShadow: '0 2px 10px rgba(0,0,0,0.07)',
    display: 'flex',
    flexDirection: 'column',
    gap: '10px'
  },
  cardTop: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center'
  },
  mtcNumber: {
    fontSize: '15px',
    fontWeight: '700',
    color: '#1a1a1a'
  },
  badgePending: {
    padding: '4px 10px',
    borderRadius: '20px',
    background: '#fef9c3',
    color: '#854d0e',
    fontSize: '12px',
    fontWeight: '500'
  },
  badgeAttested: {
    padding: '4px 10px',
    borderRadius: '20px',
    background: '#dcfce7',
    color: '#166534',
    fontSize: '12px',
    fontWeight: '500'
  },
  cardDate: {
    fontSize: '12px',
    color: '#888',
    margin: 0
  },
  cardActions: {
    display: 'flex',
    flexDirection: 'column',
    gap: '8px',
    marginTop: '4px'
  },
  downloadBtn: {
    textAlign: 'center',
    padding: '9px',
    borderRadius: '8px',
    background: '#2563eb',
    color: '#fff',
    fontSize: '13px',
    fontWeight: '600',
    textDecoration: 'none'
  },
  verifyLink: {
    textAlign: 'center',
    padding: '9px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    color: '#555',
    fontSize: '13px',
    fontWeight: '500',
    textDecoration: 'none'
  },
  itemsBtn: {
    padding: '9px',
    borderRadius: '8px',
    border: 'none',
    background: '#2563eb',
    color: '#fff',
    fontSize: '13px',
    fontWeight: '600',
    cursor: 'pointer',
    marginTop: '4px'
  },
  mtcTable: {
    width: '100%',
    borderCollapse: 'collapse',
    background: '#fff',
    borderRadius: '12px',
    overflow: 'hidden',
    boxShadow: '0 2px 12px rgba(0,0,0,0.08)'
  },
  th: {
    textAlign: 'left',
    padding: '12px 16px',
    fontSize: '12px',
    color: '#888',
    fontWeight: '600',
    textTransform: 'uppercase',
    borderBottom: '2px solid #f0f0f0',
    background: '#fafafa'
  },
  td: {
    padding: '12px 16px',
    fontSize: '13px',
    color: '#333',
    borderBottom: '1px solid #f5f5f5'
  },
  rowActions: {
    display: 'flex',
    gap: '8px'
  },
  viewBtn: {
    padding: '6px 14px',
    borderRadius: '6px',
    border: 'none',
    background: '#2563eb',
    color: '#fff',
    fontSize: '12px',
    fontWeight: '600',
    cursor: 'pointer'
  }
}