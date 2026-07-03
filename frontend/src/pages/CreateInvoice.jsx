// CreateInvoice.jsx
import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import API from '../api'

export default function CreateInvoice() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    invoice_no: '',
    invoice_date: '',
    customer_po_no: '',
    customer_po_date: '',
    customer_name: ''
  })
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  async function handleSubmit() {
    if (!form.invoice_no || !form.customer_name) {
      setError('Invoice No and Customer Name are required.')
      return
    }

    setSaving(true)
    setError('')
    try {
      const payload = {
        ...form,
        invoice_date: form.invoice_date || null,
        customer_po_date: form.customer_po_date || null
      }
      const res = await API.post('/invoice/', payload)
      navigate(`/invoices/${res.data.id}`)
    } catch (err) {
      if (err.response?.status === 401) {
        navigate('/login')
      } else {
        setError(err.response?.data?.detail || 'Failed to create invoice.')
      }
    } finally {
      setSaving(false)
    }
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <button style={styles.backBtn} onClick={() => navigate('/invoices')}>
          ← Back
        </button>
        <h1 style={styles.title}>New Invoice</h1>
        <div />
      </div>

      <div style={styles.card}>
        <label style={styles.label}>Invoice No *</label>
        <input
          style={styles.input}
          name="invoice_no"
          placeholder="e.g. 1233"
          value={form.invoice_no}
          onChange={handleChange}
        />

        <label style={styles.label}>Invoice Date</label>
        <input
          style={styles.input}
          type="date"
          name="invoice_date"
          value={form.invoice_date}
          onChange={handleChange}
        />

        <label style={styles.label}>Customer Name *</label>
        <input
          style={styles.input}
          name="customer_name"
          placeholder="e.g. ABC Oil & Gas"
          value={form.customer_name}
          onChange={handleChange}
        />

        <label style={styles.label}>Customer PO No</label>
        <input
          style={styles.input}
          name="customer_po_no"
          placeholder="e.g. PO-1001"
          value={form.customer_po_no}
          onChange={handleChange}
        />

        <label style={styles.label}>Customer PO Date</label>
        <input
          style={styles.input}
          type="date"
          name="customer_po_date"
          value={form.customer_po_date}
          onChange={handleChange}
        />

        {error && <p style={styles.error}>{error}</p>}

        <button
          style={{ ...styles.submitBtn, opacity: saving ? 0.7 : 1 }}
          onClick={handleSubmit}
          disabled={saving}
        >
          {saving ? 'Creating...' : 'Create Invoice'}
        </button>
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
    fontSize: '18px',
    fontWeight: '600',
    color: '#1a1a1a'
  },
  card: {
    maxWidth: '480px',
    margin: '40px auto',
    background: '#fff',
    borderRadius: '12px',
    padding: '32px',
    boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
    display: 'flex',
    flexDirection: 'column',
    gap: '6px'
  },
  label: {
    fontSize: '12px',
    color: '#888',
    fontWeight: '500',
    marginTop: '12px'
  },
  input: {
    padding: '10px 12px',
    borderRadius: '8px',
    border: '1px solid #e5e7eb',
    fontSize: '14px',
    outline: 'none',
    width: '100%'
  },
  error: {
    color: 'red',
    fontSize: '13px',
    marginTop: '12px'
  },
  submitBtn: {
    marginTop: '20px',
    padding: '13px',
    borderRadius: '8px',
    border: 'none',
    background: '#2563eb',
    color: '#fff',
    fontSize: '15px',
    fontWeight: '600',
    cursor: 'pointer'
  }
}