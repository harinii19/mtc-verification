// MTCDetail.jsx
import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Document, Page, pdfjs } from 'react-pdf'
import API from '../api'
import 'react-pdf/dist/Page/AnnotationLayer.css'
import 'react-pdf/dist/Page/TextLayer.css'

// pdfjs.GlobalWorkerOptions.workerSrc = `https://cdnjs.cloudflare.com/ajax/libs/pdf.js/${pdfjs.version}/pdf.worker.min.js`

// For rendering pdf
pdfjs.GlobalWorkerOptions.workerSrc = new URL(
    'pdfjs-dist/build/pdf.worker.min.mjs',
    import.meta.url
).toString()

export default function MTCDetail() {
    const { id } = useParams()
    const navigate = useNavigate()

    const [mtc, setMtc] = useState(null)
    const [pdfUrl, setPdfUrl] = useState(null)
    const [numPages, setNumPages] = useState(null)
    const [attesting, setAttesting] = useState(false)
    const [pdfWidth, setPdfWidth] = useState(800)

    const [form, setForm] = useState({
        order_number: '',
        po_number: '',
        invoice_number: '',
        description: '',
        quantity: '',
        heat_number: ''
    })

    useEffect(() => {
        fetchMTC()
        fetchPDF()
    }, [id])

    async function fetchMTC() {
        try {
            const res = await API.get(`/mtc/${id}`)
            setMtc(res.data)
        } catch (err) {
            if (err.response?.status === 401) navigate('/login')
        }
    }

    // async function fetchPDF() {
    //     try {
    //         const res = await API.get(`/mtc/${id}/file`, {
    //             responseType: 'blob'
    //         })
    //         const url = URL.createObjectURL(res.data)
    //         setPdfUrl(url)
    //     } catch (err) {
    //         console.error('Failed to load PDF', err)
    //     }
    // }

    async function fetchPDF() {
        try {
            const start = performance.now()

            const res = await API.get(`/mtc/${id}/file`, {
                responseType: 'blob'
            })

            const end = performance.now()

            console.log(
                'PDF Size:',
                (res.data.size / 1024 / 1024).toFixed(2),
                'MB'
            )

            console.log(
                'Download Time:',
                ((end - start) / 1000).toFixed(2),
                'seconds'
            )

            const url = URL.createObjectURL(res.data)
            setPdfUrl(url)

        } catch (err) {
            console.error('Failed to load PDF', err)
        }
    }

    function handleFormChange(e) {
        setForm({ ...form, [e.target.name]: e.target.value })
    }

    async function handleAttest() {
        if (!form.order_number || !form.po_number || !form.description || !form.quantity) {
            alert('Please fill in all required fields!')
            return
        }

        setAttesting(true)
        try {
            const res = await API.post(`/attest/${id}`, {
                ...form,
                quantity: parseFloat(form.quantity)
            })
            alert(`Attested successfully!\n\nVerify URL:\n${res.data.verify_url}`)
            navigate('/dashboard')
        } catch (err) {
            alert(err.response?.data?.detail || 'Attestation failed!')
        } finally {
            setAttesting(false)
        }
    }

    return (
        <div style={styles.container}>

            {/* Header */}
            <div style={styles.header}>
                <button style={styles.backBtn} onClick={() => navigate('/dashboard')}>
                    ← Back
                </button>
                <h1 style={styles.title}>
                    {mtc?.original_filename || 'Loading...'}
                </h1>
                <div />
            </div>

            {/* Main content */}
            <div style={styles.main}>

                {/* Left — PDF Viewer */}
                <div
                    style={styles.pdfPanel}
                    ref={(el) => {
                        if (el) {
                            setPdfWidth(el.clientWidth - 60)
                        }
                    }}
                >
                    {pdfUrl ? (
                        <Document
                            file={pdfUrl}
                            onLoadSuccess={({ numPages }) => setNumPages(numPages)}
                        >
                            {Array.from({ length: numPages || 0 }, (_, i) => (
                                <div
                                    key={i + 1}
                                    style={{
                                        display: 'flex',
                                        justifyContent: 'center',
                                        marginBottom: '40px'
                                    }}
                                >
                                    <div
                                        style={{
                                            background: '#fff',
                                            boxShadow: '0 4px 12px rgba(0,0,0,0.15)',
                                            padding: '10px'
                                        }}
                                    >
                                        <Page
                                            pageNumber={i + 1}
                                            width={pdfWidth}
                                        />
                                    </div>
                                </div>
                            ))}
                        </Document>
                    ) : (
                        <p style={styles.message}>Loading PDF...</p>
                    )}
                </div>

                {/* Right — Order Form */}
                <div style={styles.formPanel}>
                    <h2 style={styles.formTitle}>Order Details</h2>

                    <label style={styles.label}>Sale Order Number *</label>
                    <input
                        style={styles.input}
                        name="order_number"
                        placeholder="e.g. SO-001"
                        value={form.order_number}
                        onChange={handleFormChange}
                    />

                    <label style={styles.label}>Customer PO Number *</label>
                    <input
                        style={styles.input}
                        name="po_number"
                        placeholder="e.g. PO-1001"
                        value={form.po_number}
                        onChange={handleFormChange}
                    />

                    <label style={styles.label}>Invoice Number</label>
                    <input
                        style={styles.input}
                        name="invoice_number"
                        placeholder="e.g. INV-001"
                        value={form.invoice_number}
                        onChange={handleFormChange}
                    />

                    <label style={styles.label}>Description *</label>
                    <input
                        style={styles.input}
                        name="description"
                        placeholder="e.g. Pipe Seamless 1/2 SCH 80"
                        value={form.description}
                        onChange={handleFormChange}
                    />

                    <label style={styles.label}>Quantity *</label>
                    <input
                        style={styles.input}
                        name="quantity"
                        type="number"
                        placeholder="e.g. 18"
                        value={form.quantity}
                        onChange={handleFormChange}
                    />

                    <label style={styles.label}>Heat Number</label>
                    <input
                        style={styles.input}
                        name="heat_number"
                        placeholder="e.g. E13072"
                        value={form.heat_number}
                        onChange={handleFormChange}
                    />

                    <button
                        style={{
                            ...styles.attestBtn,
                            opacity: attesting ? 0.7 : 1
                        }}
                        onClick={handleAttest}
                        disabled={attesting}
                    >
                        {attesting ? 'Attesting...' : 'ATTEST'}
                    </button>
                </div>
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
        fontSize: '16px',
        fontWeight: '600',
        color: '#1a1a1a',
        maxWidth: '500px',
        overflow: 'hidden',
        textOverflow: 'ellipsis',
        whiteSpace: 'nowrap'
    },
    main: {
        display: 'flex',
        gap: '20px',
        padding: '20px',
        alignItems: 'flex-start'
    },
    pdfPanel: {
        flex: 2,
        background: '#d1d5db',
        borderRadius: '12px',
        padding: '24px',
        boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
        overflowY: 'auto',
        maxHeight: 'calc(100vh - 100px)'
    },
    formPanel: {
        width: '340px',
        background: '#fff',
        borderRadius: '12px',
        padding: '24px',
        boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
        display: 'flex',
        flexDirection: 'column',
        gap: '8px',
        position: 'sticky',
        top: '24px'
    },
    formTitle: {
        fontSize: '16px',
        fontWeight: '600',
        marginBottom: '8px',
        color: '#1a1a1a'
    },
    label: {
        fontSize: '12px',
        color: '#888',
        fontWeight: '500',
        marginTop: '4px'
    },
    input: {
        padding: '10px 12px',
        borderRadius: '8px',
        border: '1px solid #e5e7eb',
        fontSize: '14px',
        outline: 'none',
        width: '100%'
    },
    attestBtn: {
        marginTop: '16px',
        padding: '14px',
        borderRadius: '8px',
        border: 'none',
        background: '#2563eb',
        color: '#fff',
        fontSize: '15px',
        fontWeight: '700',
        cursor: 'pointer',
        letterSpacing: '0.5px'
    },
    message: {
        color: '#888',
        textAlign: 'center',
        padding: '40px 0'
    }
}