// InvoiceList.jsx
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import API from '../api'

export default function InvoiceList() {
  const [invoices, setInvoices] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const navigate = useNavigate()

  useEffect(() => {
    fetchInvoices()
  }, [])

  async function fetchInvoices() {
    try {
      const res = await API.get('/invoice')
      setInvoices(res.data)
    } catch (err) {
      if (err.response?.status === 401) navigate('/login')
    } finally {
      setLoading(false)
    }
  }

  function handleLogout() {
    localStorage.removeItem('token')
    navigate('/login')
  }

  const filtered = invoices.filter((inv) => {
    const term = search.toLowerCase()
    return (
      inv.invoice_no?.toLowerCase().includes(term) ||
      inv.customer_name?.toLowerCase().includes(term)
    )
  })

  // Expects backend to return a rolled-up status string per invoice,
  // e.g. inv.mtc_summary = "2 MTCs — 1 Pending, 1 Attested"
  // Adjust this if your /invoice endpoint shapes it differently.
  function renderStatus(inv) {
    if (!inv.mtc_summary) return <span style={styles.badgeEmpty}>No MTCs yet</span>
    return <span style={styles.badge}>{inv.mtc_summary}</span>
  }

  return (
    <div style={styles.container}>

      {/* Header */}
      <div style={styles.header}>
        <h1 style={styles.title}>Wootz MTC Verification</h1>
        <button style={styles.logoutBtn} onClick={handleLogout}>
          Logout
        </button>
      </div>

      {/* Content */}
      <div style={styles.content}>

        <div style={styles.sectionHeader}>
          <h2 style={styles.sectionTitle}>Invoices</h2>

          <div style={styles.headerActions}>
            <input
              style={styles.search}
              type="text"
              placeholder="Search invoice no or customer..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
            <button
              style={styles.newBtn}
              onClick={() => navigate('/invoices/new')}
            >
              + New Invoice
            </button>
          </div>
        </div>

        {loading ? (
          <p style={styles.message}>Loading...</p>
        ) : filtered.length === 0 ? (
          <p style={styles.message}>No invoices found.</p>
        ) : (
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>Invoice No</th>
                <th style={styles.th}>Customer</th>
                <th style={styles.th}>PO No</th>
                <th style={styles.th}>Invoice Date</th>
                <th style={styles.th}>MTC Status</th>
                <th style={styles.th}>Action</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((inv) => (
                <tr key={inv.id} style={styles.tr}>
                  <td style={styles.td}>{inv.invoice_no}</td>
                  <td style={styles.td}>{inv.customer_name}</td>
                  <td style={styles.td}>{inv.customer_po_no}</td>
                  <td style={styles.td}>
                    {inv.invoice_date
                      ? new Date(inv.invoice_date).toLocaleDateString()
                      : '—'}
                  </td>
                  <td style={styles.td}>{renderStatus(inv)}</td>
                  <td style={styles.td}>
                    <button
                      style={styles.viewBtn}
                      onClick={() => navigate(`/invoices/${inv.id}`)}
                    >
                      Open
                    </button>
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
  title: {
    fontSize: '20px',
    fontWeight: '600',
    color: '#1a1a1a'
  },
  logoutBtn: {
    padding: '8px 16px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    background: '#fff',
    cursor: 'pointer',
    fontSize: '14px',
    color: '#555'
  },
  content: {
    maxWidth: '1100px',
    margin: '40px auto',
    background: '#fff',
    borderRadius: '12px',
    padding: '32px',
    boxShadow: '0 2px 12px rgba(0,0,0,0.08)'
  },
  sectionHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '24px',
    gap: '16px'
  },
  sectionTitle: {
    fontSize: '18px',
    fontWeight: '600',
    color: '#1a1a1a'
  },
  headerActions: {
    display: 'flex',
    gap: '12px'
  },
  search: {
    padding: '9px 14px',
    borderRadius: '8px',
    border: '1px solid #ddd',
    fontSize: '14px',
    outline: 'none',
    width: '260px'
  },
  newBtn: {
    padding: '9px 18px',
    borderRadius: '8px',
    border: 'none',
    background: '#2563eb',
    color: '#fff',
    fontSize: '14px',
    fontWeight: '600',
    cursor: 'pointer',
    whiteSpace: 'nowrap'
  },
  message: {
    color: '#888',
    textAlign: 'center',
    padding: '40px 0'
  },
  table: {
    width: '100%',
    borderCollapse: 'collapse'
  },
  th: {
    textAlign: 'left',
    padding: '12px 16px',
    borderBottom: '2px solid #f0f0f0',
    fontSize: '13px',
    color: '#888',
    fontWeight: '600',
    textTransform: 'uppercase'
  },
  tr: {
    borderBottom: '1px solid #f5f5f5'
  },
  td: {
    padding: '14px 16px',
    fontSize: '14px',
    color: '#333'
  },
  badge: {
    padding: '4px 10px',
    borderRadius: '20px',
    background: '#fef9c3',
    color: '#854d0e',
    fontSize: '12px',
    fontWeight: '500'
  },
  badgeEmpty: {
    padding: '4px 10px',
    borderRadius: '20px',
    background: '#f3f4f6',
    color: '#9ca3af',
    fontSize: '12px',
    fontWeight: '500'
  },
  viewBtn: {
    padding: '7px 14px',
    borderRadius: '6px',
    border: 'none',
    background: '#2563eb',
    color: '#fff',
    fontSize: '13px',
    cursor: 'pointer',
    fontWeight: '500'
  }
}