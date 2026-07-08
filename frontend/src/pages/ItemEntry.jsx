// // ItemEntry.jsx
// import { useEffect, useState } from 'react'
// import { useNavigate, useParams } from 'react-router-dom'
// import { Document, Page, pdfjs } from 'react-pdf'
// import API from '../api'
// import 'react-pdf/dist/Page/AnnotationLayer.css'
// import 'react-pdf/dist/Page/TextLayer.css'

// pdfjs.GlobalWorkerOptions.workerSrc = new URL(
//     'pdfjs-dist/build/pdf.worker.min.mjs',
//     import.meta.url
// ).toString()

// const EMPTY_ITEM = {
//     wootz_sku: '',
//     wootz_item_desc: '',
//     po_line_no: '',
//     customer_part_no: '',
//     customer_item_desc: '',
//     heat_no: '',
//     lot_no: '',
//     qty_supplied: '',
//     unique_serial_no: '',
//     uom: '',
//     page_start: '',
//     page_end: ''
// }

// export default function ItemEntry() {
//     const { mtcId } = useParams()
//     const navigate = useNavigate()

//     const [mtc, setMtc] = useState(null)
//     const [pdfUrl, setPdfUrl] = useState(null)
//     const [numPages, setNumPages] = useState(null)
//     const [pdfWidth, setPdfWidth] = useState(500)

//     const [form, setForm] = useState(EMPTY_ITEM)
//     const [items, setItems] = useState([])

//     const [attestationMode, setAttestationMode] = useState('item_specific')
//     const [byName, setByName] = useState('')

//     const [saving, setSaving] = useState(false)
//     const [attesting, setAttesting] = useState(false)
//     const [error, setError] = useState('')

//     const [showConfirmModal, setShowConfirmModal] = useState(false)

//     useEffect(() => {
//         fetchMTC()
//         fetchPDF()
//         fetchExistingItems()
//     }, [mtcId])

//     useEffect(() => {
//         return () => {
//             if (pdfUrl) {
//                 URL.revokeObjectURL(pdfUrl)
//             }
//         }
//     }, [pdfUrl])

//     async function fetchMTC() {
//         try {
//             const res = await API.get(`/mtc/${mtcId}`)
//             setMtc(res.data)
//         } catch (err) {
//             if (err.response?.status === 401) navigate('/login')
//         }
//     }

//     async function fetchPDF() {
//         try {
//             const res = await API.get(`/mtc/${mtcId}/file`, {
//                 responseType: 'blob'
//             })

//             const url = URL.createObjectURL(res.data)
//             setPdfUrl(url)

//         } catch (err) {
//             console.error('Failed to load PDF', err)
//         }
//     }

//     async function fetchExistingItems() {
//         try {
//             const res = await API.get(`/mtc/${mtcId}/items`)
//             if (res.data.length > 0) {
//                 setItems(
//                     res.data.map((i) => ({
//                         ...i,
//                         qty_supplied: i.qty_supplied ?? '',
//                         page_start: i.page_start ?? '',
//                         page_end: i.page_end ?? ''
//                     }))
//                 )
//             }
//         } catch (err) {
//             // No items yet — fine, just start empty
//         }
//     }

//     function handlePageClick(pageNum) {
//         if (mtc?.status === 'Attested') return
//         if (attestationMode !== 'item_specific') return

//         setForm((prev) => {
//             // If page_start is empty, this click sets it
//             if (!prev.page_start) {
//                 return { ...prev, page_start: pageNum }
//             }
//             // If page_start is set but page_end isn't, this click sets page_end
//             if (!prev.page_end) {
//                 // Guard: page_end should be >= page_start
//                 if (pageNum < prev.page_start) {
//                     return { ...prev, page_start: pageNum, page_end: '' }
//                 }
//                 return { ...prev, page_end: pageNum }
//             }
//             // Both already set — clicking again starts a fresh range
//             return { ...prev, page_start: pageNum, page_end: '' }
//         })
//     }

//     function handleFormChange(e) {
//         setForm({ ...form, [e.target.name]: e.target.value })
//     }

//     function handleAddItem() {
//         const baseFieldsMissing =
//             !form.wootz_sku.trim() ||
//             !form.wootz_item_desc.trim() ||
//             !form.po_line_no.trim() ||
//             !form.customer_part_no.trim() ||
//             !form.customer_item_desc.trim() ||
//             !form.qty_supplied

//         const pageFieldsMissing =
//             attestationMode === 'item_specific' &&
//             (!form.page_start || !form.page_end)

//         if (baseFieldsMissing || pageFieldsMissing) {
//             alert("Please fill all required fields.")
//             return
//         }

//         if (attestationMode === 'item_specific') {
//             const newStart = parseInt(form.page_start, 10)
//             const newEnd = parseInt(form.page_end, 10)

//             // Guard: reject page numbers that don't exist in the PDF
//             if (newStart < 1 || newEnd > numPages) {
//                 alert(`Pages must be between 1 and ${numPages}.`)
//                 setForm((prev) => ({ ...prev, page_start: '', page_end: '' }))
//                 return
//             }

//             if (newStart > newEnd) {
//                 alert("Page Start cannot be greater than Page End.")
//                 setForm((prev) => ({ ...prev, page_start: '', page_end: '' }))
//                 return
//             }

//             const overlapping = items.some((existing) => {
//                 const existingStart = parseInt(existing.page_start, 10)
//                 const existingEnd = parseInt(existing.page_end, 10)
//                 return newStart <= existingEnd && newEnd >= existingStart
//             })

//             if (overlapping) {
//                 alert("These pages overlap with another item already added. Each page can only belong to one item.")
//                 setForm((prev) => ({ ...prev, page_start: '', page_end: '' }))
//                 return
//             }
//         }

//         setItems([...items, form])
//         setForm(EMPTY_ITEM)
//     }

//     function handleRemoveItem(index) {
//         setItems(items.filter((_, i) => i !== index))
//     }

//     function cleanItemsForSubmit() {
//         return items.map((item) => ({
//             ...item,
//             qty_supplied: item.qty_supplied === '' ? null : parseFloat(item.qty_supplied),
//             page_start: item.page_start === '' ? null : parseInt(item.page_start, 10),
//             page_end: item.page_end === '' ? null : parseInt(item.page_end, 10)
//         }))
//     }

//     async function handleSaveItems() {
//         if (items.length === 0) {
//             setError('Add at least one item before saving.')
//             return
//         }
//         setSaving(true)
//         setError('')
//         try {
//             await API.post(`/mtc/${mtcId}/items`, { items: cleanItemsForSubmit() })
//             alert('Items saved.')
//         } catch (err) {
//             if (err.response?.status === 401) navigate('/login')
//             else setError(err.response?.data?.detail || 'Failed to save items.')
//         } finally {
//             setSaving(false)
//         }
//     }

//     // async function handleGenerateAttest() {
//     //     if (items.length === 0) {
//     //         setError('Add at least one item before generating.')
//     //         return
//     //     }
//     //     if (!byName.trim()) {
//     //         setError('Please enter the name for "Attested By" before generating.')
//     //         return
//     //     }
//     //     setAttesting(true)
//     //     setError('')
//     //     try {
//     //         await API.post(`/attest/${mtcId}`, {
//     //             attestation_mode: attestationMode,
//     //             items: cleanItemsForSubmit(),
//     //             by_name: byName.trim()
//     //         })
//     //         alert('MTC attested successfully!')
//     //         navigate(`/invoices/${mtc.invoice_id}`)
//     //     } catch (err) {
//     //         if (err.response?.status === 401) navigate('/login')
//     //         else setError(err.response?.data?.detail || 'Attestation failed.')
//     //     } finally {
//     //         setAttesting(false)
//     //     }
//     // }
//     function handleOpenConfirm() {
//         if (items.length === 0) {
//             setError('Add at least one item before generating.')
//             return
//         }
//         if (!byName.trim()) {
//             setError('Please enter the name for "Attested By" before generating.')
//             return
//         }
//         setError('')
//         setShowConfirmModal(true)
//     }

//     async function handleConfirmAttest() {
//         setShowConfirmModal(false)
//         setAttesting(true)
//         setError('')
//         try {
//             await API.post(`/attest/${mtcId}`, {
//                 attestation_mode: attestationMode,
//                 items: cleanItemsForSubmit(),
//                 by_name: byName.trim()
//             })
//             alert('MTC endorsed successfully!')
//             navigate(`/invoices/${mtc.invoice_id}`)
//         } catch (err) {
//             if (err.response?.status === 401) navigate('/login')
//             else setError(err.response?.data?.detail || 'Endorsement failed.')
//         } finally {
//             setAttesting(false)
//         }
//     }

//     if (attesting) {
//         return (
//             <div style={styles.processingScreen}>
//                 <div style={styles.spinner} />
//                 <p style={styles.processingText}>Generating endorsed certificate...</p>
//                 <p style={styles.processingSubtext}>This may take a moment — please don't close this tab.</p>
//             </div>
//         )
//     }

//     return (
//         <div style={styles.container}>

//             {/* Header */}
//             <div style={styles.header}>
//                 <button
//                     style={styles.backBtn}
//                     onClick={() => navigate(mtc ? `/invoices/${mtc.invoice_id}` : '/invoices')}
//                 >
//                     ← Back
//                 </button>
//                 <h1 style={styles.title}>
//                     {mtc ? `Invoice ${mtc.invoice?.invoice_no} — ${mtc.invoice?.customer_name}` : 'Loading...'}
//                     {mtc && <span style={styles.subtitle}> · MTC-{String(mtc.id).padStart(3, '0')}</span>}
//                 </h1>
//                 <span style={mtc?.status === 'Attested' ? styles.badgeAttested : styles.badgePending}>
//                     {mtc?.status || ''}
//                 </span>
//             </div>

//             <div style={styles.main}>

//                 {/* Left — PDF Viewer */}
//                 <div
//                     style={styles.pdfPanel}
//                     ref={(el) => {
//                         if (el) setPdfWidth(el.clientWidth - 60)
//                     }}
//                 >
//                     {/* <h3 style={styles.panelTitle}>Original MTC PDF</h3> */}
//                     {pdfUrl ? (
//                         <Document
//                             file={pdfUrl}
//                             onLoadSuccess={({ numPages }) => setNumPages(numPages)}
//                         >
//                             {/* {Array.from({ length: numPages || 0 }, (_, i) => (
//                                 <div key={i + 1} style={styles.pdfPageWrapper}>
//                                     <div style={styles.pdfPageNumber}>Page {i + 1}</div>
//                                     <div style={styles.pdfPageShadow}>
//                                         <Page pageNumber={i + 1} width={pdfWidth} />
//                                     </div>
//                                 </div>
//                             ))} */}
//                             {Array.from({ length: numPages || 0 }, (_, i) => {
//                                 const pageNum = i + 1
//                                 const isStart = form.page_start === pageNum
//                                 const isEnd = form.page_end === pageNum
//                                 const inRange = form.page_start && form.page_end &&
//                                     pageNum >= form.page_start && pageNum <= form.page_end

//                                 return (
//                                     <div
//                                         key={pageNum}
//                                         style={styles.pdfPageWrapper}
//                                         onClick={() => handlePageClick(pageNum)}
//                                     >
//                                         <div style={styles.pdfPageNumber}>
//                                             Page {pageNum}
//                                             {isStart && ' (start)'}
//                                             {isEnd && ' (end)'}
//                                         </div>
//                                         <div
//                                             style={{
//                                                 ...styles.pdfPageShadow,
//                                                 cursor: 'pointer',
//                                                 outline: (isStart || isEnd) ? '3px solid #2563eb'
//                                                     : inRange ? '2px solid #93c5fd' : 'none'
//                                             }}
//                                         >
//                                             <Page pageNumber={pageNum} width={pdfWidth} />
//                                         </div>
//                                     </div>
//                                 )
//                             })}
//                         </Document>
//                     ) : (
//                         <p style={styles.message}>Loading PDF...</p>
//                     )}
//                 </div>

//                 {/* Right — Form + Toggle + Summary */}
//                 <div style={styles.rightPanel}>

//                     {/* Attestation mode toggle */}
//                     <div style={styles.modeCard}>
//                         <h3 style={styles.panelTitle}>Endorsement Mode</h3>
//                         <label style={styles.radioLabel}>
//                             <input
//                                 type="radio"
//                                 checked={attestationMode === 'item_specific'}
//                                 onChange={() => setAttestationMode('item_specific')}
//                             />
//                             Single-Item-Per-Page
//                         </label>
//                         <label style={styles.radioLabel}>
//                             <input
//                                 type="radio"
//                                 checked={attestationMode === 'common_footer_only'}
//                                 onChange={() => setAttestationMode('common_footer_only')}
//                             />
//                             Multiple-Item-Per-Page
//                         </label>
//                     </div>
//                     <div style={styles.modeCard}>
//                         <h3 style={styles.panelTitle}>Endorsed By</h3>
//                         <input
//                             style={{ ...styles.input, maxWidth: '250px' }}
//                             type="text"
//                             placeholder="Enter name"
//                             value={byName}
//                             onChange={(e) => setByName(e.target.value)}
//                             disabled={mtc?.status === 'Attested'}
//                         />
//                     </div>

//                     {/* Add item form */}
//                     <div style={styles.formCard}>
//                         <h3 style={styles.panelTitle}>Add Item</h3>

//                         <div style={styles.formGrid}>

//                             <div>
//                                 <label style={styles.label}>PO Line Number</label>
//                                 <input
//                                     style={styles.input}
//                                     name="po_line_no"
//                                     value={form.po_line_no}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             <div>
//                                 <label style={styles.label}>Customer Part Number</label>
//                                 <input
//                                     style={styles.input}
//                                     name="customer_part_no"
//                                     value={form.customer_part_no}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             <div style={{ gridColumn: '1 / -1' }}>
//                                 <label style={styles.label}>Customer Item Description</label>
//                                 <textarea
//                                     style={styles.input}
//                                     name="customer_item_desc"
//                                     value={form.customer_item_desc}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             <div>
//                                 <label style={styles.label}>Wootz SKU</label>
//                                 <input
//                                     style={styles.input}
//                                     name="wootz_sku"
//                                     value={form.wootz_sku}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             <div>
//                                 <label style={styles.label}>Wootz Item Description</label>
//                                 <textarea
//                                     style={styles.input}
//                                     name="wootz_item_desc"
//                                     value={form.wootz_item_desc}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             <div>
//                                 <label style={styles.label}>Heat Number</label>
//                                 <input
//                                     style={styles.input}
//                                     name="heat_no"
//                                     value={form.heat_no}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             <div>
//                                 <label style={styles.label}>Lot Number</label>
//                                 <input
//                                     style={styles.input}
//                                     name="lot_no"
//                                     value={form.lot_no}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             <div>
//                                 <label style={styles.label}>Quantity Supplied</label>
//                                 <input
//                                     style={styles.input}
//                                     type="number"
//                                     name="qty_supplied"
//                                     value={form.qty_supplied}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             <div>
//                                 <label style={styles.label}>Unit of Measure</label>
//                                 <input
//                                     style={styles.input}
//                                     name="uom"
//                                     value={form.uom}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div>

//                             {attestationMode === 'item_specific' && (
//                                 <>
//                                     <div>
//                                         <label style={styles.label}>Page Start</label>
//                                         <input
//                                             style={styles.input}
//                                             type="number"
//                                             name="page_start"
//                                             value={form.page_start}
//                                             onChange={handleFormChange}
//                                             disabled={mtc?.status === 'Attested'}
//                                         />
//                                     </div>

//                                     <div>
//                                         <label style={styles.label}>Page End</label>
//                                         <input
//                                             style={styles.input}
//                                             type="number"
//                                             name="page_end"
//                                             value={form.page_end}
//                                             onChange={handleFormChange}
//                                             disabled={mtc?.status === 'Attested'}
//                                         />
//                                     </div>
//                                 </>
//                             )}

//                             {/* <div style={{ gridColumn: '1 / -1' }}>
//                                 <label style={styles.label}>Unique Serial Number</label>
//                                 <input
//                                     style={styles.input}
//                                     name="unique_serial_no"
//                                     value={form.unique_serial_no}
//                                     onChange={handleFormChange}
//                                     disabled={mtc?.status === 'Attested'}
//                                 />
//                             </div> */}

//                         </div>

//                         <button style={styles.addBtn} onClick={handleAddItem}>
//                             + Add item to summary
//                         </button>
//                     </div>

//                     {/* Live summary table */}
//                     <div style={styles.summaryCard}>
//                         <h3 style={styles.panelTitle}>Summary sheet preview</h3>

//                         {items.length === 0 ? (
//                             <p style={styles.message}>No items added yet.</p>
//                         ) : (
//                             <table style={styles.summaryTable}>
//                                 <thead>
//                                     <tr>
//                                         <th style={styles.th}>SKU / desc</th>
//                                         <th style={styles.th}>PO line</th>
//                                         <th style={styles.th}>Heat / lot</th>
//                                         <th style={styles.th}>Qty</th>
//                                         {attestationMode === 'item_specific' && <th style={styles.th}>Pages</th>}
//                                         {/* <th style={styles.th}>Serial no</th> */}
//                                         <th style={styles.th}></th>
//                                     </tr>
//                                 </thead>
//                                 <tbody>
//                                     {items.map((item, index) => (
//                                         <tr key={index}>
//                                             <td style={styles.td}>{item.wootz_sku} — {item.wootz_item_desc}</td>
//                                             <td style={styles.td}>{item.po_line_no}</td>
//                                             <td style={styles.td}>{item.heat_no} / {item.lot_no}</td>
//                                             <td style={styles.td}>{item.qty_supplied} {item.uom}</td>
//                                             {attestationMode === 'item_specific' && (
//                                                 <td style={styles.td}>{item.page_start}–{item.page_end}</td>
//                                             )}
//                                             {/* <td style={styles.td}>{item.unique_serial_no}</td> */}
//                                             <td style={styles.td}>
//                                                 <button style={styles.removeBtn} onClick={() => handleRemoveItem(index)}>
//                                                     ✕
//                                                 </button>
//                                             </td>
//                                         </tr>
//                                     ))}
//                                 </tbody>
//                             </table>
//                         )}

//                         {error && <p style={styles.error}>{error}</p>}

//                         <div style={styles.actionRow}>
//                             <button
//                                 style={{ ...styles.saveBtn, opacity: saving ? 0.7 : 1 }}
//                                 onClick={handleSaveItems}
//                                 disabled={saving || mtc?.status === 'Attested'}
//                             >
//                                 {saving ? 'Saving...' : 'Save Items'}
//                             </button>
//                             {/* <button
//                                 style={{ ...styles.attestBtn, opacity: mtc?.status === 'Attested' ? 0.5 : 1 }}
//                                 onClick={handleGenerateAttest}
//                                 disabled={mtc?.status === 'Attested'}
//                             >
//                                 {mtc?.status === 'Attested' ? 'Already Attested' : 'Generate & Attest'}
//                             </button> */}
//                             <button
//                                 style={{ ...styles.attestBtn, opacity: mtc?.status === 'Attested' ? 0.5 : 1 }}
//                                 onClick={handleOpenConfirm}
//                                 disabled={mtc?.status === 'Attested'}
//                             >
//                                 {mtc?.status === 'Attested' ? 'Already Endorsed' : 'Generate & Endorse'}
//                             </button>
//                         </div>
//                     </div>

//                 </div>
//             </div>
//             {showConfirmModal && (
//                 <div style={styles.modalOverlay}>
//                     <div style={styles.modalBox}>
//                         <h2 style={styles.modalTitle}>Confirm Endorsement</h2>
//                         <p style={styles.modalSubtext}>
//                             Please review before generating the final certificate. This action cannot be undone.
//                         </p>

//                         <div style={styles.modalSection}>
//                             <span style={styles.modalLabel}>Invoice</span>
//                             <span style={styles.modalValue}>
//                                 {mtc?.invoice?.invoice_no} — {mtc?.invoice?.customer_name}
//                             </span>
//                         </div>

//                         <div style={styles.modalSection}>
//                             <span style={styles.modalLabel}>Endorsement Mode</span>
//                             <span style={styles.modalValue}>
//                                 {attestationMode === 'item_specific' ? 'Single-Item-Per-Page' : 'Multi-Item-Per-Page'}
//                             </span>
//                         </div>

//                         <div style={styles.modalSection}>
//                             <span style={styles.modalLabel}>Endorsed By</span>
//                             <span style={styles.modalValue}>{byName}</span>
//                         </div>

//                         <div style={styles.modalSection}>
//                             <span style={styles.modalLabel}>Items ({items.length})</span>
//                         </div>

//                         <div style={styles.modalItemsScroll}>
//                             <table style={styles.summaryTable}>
//                                 <thead>
//                                     <tr>
//                                         <th style={styles.th}>SKU / desc</th>
//                                         <th style={styles.th}>PO line</th>
//                                         <th style={styles.th}>Heat / lot</th>
//                                         <th style={styles.th}>Qty</th>
//                                         {attestationMode === 'item_specific' && <th style={styles.th}>Pages</th>}
//                                     </tr>
//                                 </thead>
//                                 <tbody>
//                                     {items.map((item, index) => (
//                                         <tr key={index}>
//                                             <td style={styles.td}>{item.wootz_sku} — {item.wootz_item_desc}</td>
//                                             <td style={styles.td}>{item.po_line_no}</td>
//                                             <td style={styles.td}>{item.heat_no} / {item.lot_no}</td>
//                                             <td style={styles.td}>{item.qty_supplied} {item.uom}</td>
//                                             {attestationMode === 'item_specific' && (
//                                                 <td style={styles.td}>{item.page_start}–{item.page_end}</td>
//                                             )}
//                                         </tr>
//                                     ))}
//                                 </tbody>
//                             </table>
//                         </div>

//                         <div style={styles.modalActions}>
//                             <button style={styles.modalCancelBtn} onClick={() => setShowConfirmModal(false)}>
//                                 Cancel
//                             </button>
//                             <button style={styles.modalConfirmBtn} onClick={handleConfirmAttest}>
//                                 Confirm & Endorse
//                             </button>
//                         </div>
//                     </div>
//                 </div>
//             )}
//         </div>
//     )
// }

// const styles = {
//     container: { minHeight: '100vh', background: '#f5f5f5' },
//     header: {
//         background: '#fff',
//         padding: '16px 32px',
//         display: 'flex',
//         justifyContent: 'space-between',
//         alignItems: 'center',
//         boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
//     },
//     backBtn: {
//         padding: '8px 16px',
//         borderRadius: '8px',
//         border: '1px solid #ddd',
//         background: '#fff',
//         cursor: 'pointer',
//         fontSize: '14px',
//         color: '#555'
//     },
//     title: { fontSize: '16px', fontWeight: '600', color: '#1a1a1a' },
//     subtitle: { color: '#888', fontWeight: '400' },
//     badgePending: {
//         padding: '4px 10px', borderRadius: '20px', background: '#fef9c3',
//         color: '#854d0e', fontSize: '12px', fontWeight: '500'
//     },
//     badgeAttested: {
//         padding: '4px 10px', borderRadius: '20px', background: '#dcfce7',
//         color: '#166534', fontSize: '12px', fontWeight: '500'
//     },
//     textarea: {
//         padding: '10px 12px',
//         borderRadius: '8px',
//         border: '1px solid #e5e7eb',
//         fontSize: '13px',
//         outline: 'none',
//         width: '100%',
//         minHeight: '60px',
//         fontFamily: 'inherit',
//         resize: 'vertical',
//         boxSizing: 'border-box'
//     },
//     label: {
//         display: 'block',
//         marginBottom: '6px',
//         fontSize: '12px',
//         fontWeight: '600',
//         color: '#555'
//     },
//     main: { display: 'flex', gap: '20px', padding: '20px', alignItems: 'flex-start' },
//     pdfPanel: {
//         flex: 1,
//         background: '#fff',
//         borderRadius: '12px',
//         padding: '20px',
//         boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
//         overflowY: 'auto',
//         maxHeight: 'calc(100vh - 100px)',
//         position: 'sticky',
//         top: '20px'
//     },
//     panelTitle: { fontSize: '14px', fontWeight: '600', color: '#1a1a1a', margin: '0 0 12px 0' },
//     pdfPageWrapper: { display: 'flex', flexDirection: 'column', alignItems: 'center', marginBottom: '24px' },
//     pdfPageNumber: { fontSize: '12px', color: '#999', marginBottom: '6px' },
//     pdfPageShadow: { background: '#fff', boxShadow: '0 4px 12px rgba(0,0,0,0.15)', padding: '8px' },
//     message: { color: '#888', textAlign: 'center', padding: '20px 0' },
//     rightPanel: { flex: 1, display: 'flex', flexDirection: 'column', gap: '16px' },
//     modeCard: {
//         background: '#fff', borderRadius: '12px', padding: '16px 20px',
//         boxShadow: '0 2px 12px rgba(0,0,0,0.08)', display: 'flex', gap: '20px', alignItems: 'center'
//     },
//     radioLabel: { display: 'flex', alignItems: 'center', gap: '6px', fontSize: '14px', color: '#333', cursor: 'pointer' },
//     formCard: { background: '#fff', borderRadius: '12px', padding: '20px', boxShadow: '0 2px 12px rgba(0,0,0,0.08)' },
//     formGrid: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '14px' },
//     input: {
//         padding: '10px 12px', borderRadius: '8px', border: '1px solid #e5e7eb',
//         fontSize: '13px', outline: 'none', width: '100%'
//     },
//     addBtn: {
//         width: '100%', padding: '12px', borderRadius: '8px', border: 'none',
//         background: '#1a1a1a', color: '#fff', fontSize: '14px', fontWeight: '600', cursor: 'pointer'
//     },
//     summaryCard: { background: '#fff', borderRadius: '12px', padding: '20px', boxShadow: '0 2px 12px rgba(0,0,0,0.08)' },
//     summaryTable: { width: '100%', borderCollapse: 'collapse', marginBottom: '12px' },
//     th: { textAlign: 'left', padding: '8px 6px', fontSize: '11px', color: '#888', borderBottom: '2px solid #f0f0f0' },
//     td: { padding: '8px 6px', fontSize: '12px', color: '#333', borderBottom: '1px solid #f5f5f5' },
//     removeBtn: { border: 'none', background: 'none', color: '#dc2626', cursor: 'pointer', fontSize: '14px' },
//     error: { color: 'red', fontSize: '13px', marginBottom: '10px' },
//     actionRow: { display: 'flex', gap: '10px' },
//     saveBtn: {
//         flex: 1, padding: '12px', borderRadius: '8px', border: '1px solid #ddd',
//         background: '#fff', color: '#333', fontSize: '14px', fontWeight: '600', cursor: 'pointer'
//     },
//     attestBtn: {
//         flex: 1, padding: '12px', borderRadius: '8px', border: 'none',
//         background: '#2563eb', color: '#fff', fontSize: '14px', fontWeight: '700', cursor: 'pointer'
//     },
//     processingScreen: {
//         height: '100vh', display: 'flex', flexDirection: 'column',
//         alignItems: 'center', justifyContent: 'center', gap: '16px', background: '#f5f5f5'
//     },
//     spinner: {
//         width: '40px', height: '40px', border: '4px solid #e5e7eb',
//         borderTopColor: '#2563eb', borderRadius: '50%',
//         animation: 'spin 0.8s linear infinite'
//     },
//     processingText: { fontSize: '16px', fontWeight: '600', color: '#1a1a1a' },
//     processingSubtext: { fontSize: '13px', color: '#888' },
//     modalOverlay: {
//         position: 'fixed',
//         top: 0, left: 0, right: 0, bottom: 0,
//         background: 'rgba(0,0,0,0.5)',
//         display: 'flex',
//         alignItems: 'center',
//         justifyContent: 'center',
//         zIndex: 1000
//     },
//     modalBox: {
//         background: '#fff',
//         borderRadius: '12px',
//         padding: '28px',
//         width: '600px',
//         maxWidth: '90vw',
//         maxHeight: '85vh',
//         overflowY: 'auto',
//         boxShadow: '0 10px 40px rgba(0,0,0,0.2)'
//     },
//     modalTitle: { fontSize: '18px', fontWeight: '700', color: '#1a1a1a', margin: '0 0 6px 0' },
//     modalSubtext: { fontSize: '13px', color: '#888', margin: '0 0 20px 0' },
//     modalSection: {
//         display: 'flex',
//         justifyContent: 'space-between',
//         padding: '8px 0',
//         borderBottom: '1px solid #f0f0f0'
//     },
//     modalLabel: { fontSize: '12px', color: '#888', fontWeight: '600' },
//     modalValue: { fontSize: '13px', color: '#1a1a1a', fontWeight: '500' },
//     modalItemsScroll: { maxHeight: '200px', overflowY: 'auto', margin: '10px 0 20px 0' },
//     modalActions: { display: 'flex', gap: '10px', marginTop: '10px' },
//     modalCancelBtn: {
//         flex: 1, padding: '12px', borderRadius: '8px', border: '1px solid #ddd',
//         background: '#fff', color: '#333', fontSize: '14px', fontWeight: '600', cursor: 'pointer'
//     },
//     modalConfirmBtn: {
//         flex: 1, padding: '12px', borderRadius: '8px', border: 'none',
//         background: '#2563eb', color: '#fff', fontSize: '14px', fontWeight: '700', cursor: 'pointer'
//     }
// }

// ItemEntry.jsx
import { useEffect, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { Document, Page, pdfjs } from 'react-pdf'
import API from '../api'
import 'react-pdf/dist/Page/AnnotationLayer.css'
import 'react-pdf/dist/Page/TextLayer.css'

pdfjs.GlobalWorkerOptions.workerSrc = new URL(
    'pdfjs-dist/build/pdf.worker.min.mjs',
    import.meta.url
).toString()

const EMPTY_ITEM = {
    wootz_sku: '',
    wootz_item_desc: '',
    po_line_no: '',
    customer_part_no: '',
    customer_item_desc: '',
    heat_no: '',
    lot_no: '',
    qty_supplied: '',
    unique_serial_no: '',
    uom: '',
    page_start: '',
    page_end: ''
}

// ---- Lazy-loaded thumbnail: only mounts its <Page> once scrolled into view ----
function Thumbnail({ pageNumber, isActive, isStart, isEnd, inRange, onClick }) {
    const [visible, setVisible] = useState(false)
    const wrapperRef = useRef(null)

    useEffect(() => {
        const el = wrapperRef.current
        if (!el) return
        const observer = new IntersectionObserver(
            (entries) => {
                if (entries[0].isIntersecting) {
                    setVisible(true)
                    observer.disconnect()
                }
            },
            { rootMargin: '150px 0px' }
        )
        observer.observe(el)
        return () => observer.disconnect()
    }, [])

    let outline = '1px solid #e5e7eb'
    if (isStart || isEnd) outline = '2px solid #2563eb'
    else if (inRange) outline = '2px solid #93c5fd'
    else if (isActive) outline = '2px solid #1a1a1a'

    return (
        <div
            ref={wrapperRef}
            onClick={() => onClick(pageNumber)}
            style={{ ...styles.thumbWrapper, outline, background: isActive ? '#f3f4f6' : '#fff' }}
        >
            {visible ? (
                <Page
                    pageNumber={pageNumber}
                    width={110}
                    renderTextLayer={false}
                    renderAnnotationLayer={false}
                    loading=""
                />
            ) : (
                <div style={styles.thumbPlaceholder} />
            )}
            <div style={styles.thumbLabel}>
                {pageNumber}{isStart && ' · S'}{isEnd && ' · E'}
            </div>
        </div>
    )
}

export default function ItemEntry() {
    const { mtcId } = useParams()
    const navigate = useNavigate()

    const [mtc, setMtc] = useState(null)
    const [pdfUrl, setPdfUrl] = useState(null)
    const [numPages, setNumPages] = useState(null)
    const [pageWidth, setPageWidth] = useState(500)
    const [currentPage, setCurrentPage] = useState(1)

    const panelRef = useRef(null)

    const [form, setForm] = useState(EMPTY_ITEM)
    const [items, setItems] = useState([])

    const [attestationMode, setAttestationMode] = useState('item_specific')
    const [byName, setByName] = useState('')

    const [saving, setSaving] = useState(false)
    const [attesting, setAttesting] = useState(false)
    const [error, setError] = useState('')

    const [showConfirmModal, setShowConfirmModal] = useState(false)

    useEffect(() => {
        fetchMTC()
        fetchPDF()
        fetchExistingItems()
    }, [mtcId])

    useEffect(() => {
        return () => {
            if (pdfUrl) {
                URL.revokeObjectURL(pdfUrl)
            }
        }
    }, [pdfUrl])

    // Measure the page panel width responsively instead of on every render via a ref callback
    useEffect(() => {
        const el = panelRef.current
        if (!el) return

        const updateWidth = () => {
            const measured = el.clientWidth - 40
            // Guard against 0/negative widths from a not-yet-settled grid layout
            // (Page renders nothing at width 0, so we never want to pass that through)
            if (measured > 100) {
                setPageWidth(measured)
            }
        }

        updateWidth()

        const resizeObserver = new ResizeObserver(updateWidth)
        resizeObserver.observe(el)
        return () => resizeObserver.disconnect()
    }, [pdfUrl])

    async function fetchMTC() {
        try {
            const res = await API.get(`/mtc/${mtcId}`)
            setMtc(res.data)
        } catch (err) {
            if (err.response?.status === 401) navigate('/login')
        }
    }

    async function fetchPDF() {
        try {
            const res = await API.get(`/mtc/${mtcId}/file`, {
                responseType: 'blob'
            })

            const url = URL.createObjectURL(res.data)
            setPdfUrl(url)

        } catch (err) {
            console.error('Failed to load PDF', err)
        }
    }

    async function fetchExistingItems() {
        try {
            const res = await API.get(`/mtc/${mtcId}/items`)
            if (res.data.length > 0) {
                setItems(
                    res.data.map((i) => ({
                        ...i,
                        qty_supplied: i.qty_supplied ?? '',
                        page_start: i.page_start ?? '',
                        page_end: i.page_end ?? ''
                    }))
                )
            }
        } catch (err) {
            // No items yet — fine, just start empty
        }
    }

    function handlePageClick(pageNum) {
        if (mtc?.status === 'Attested') return
        if (attestationMode !== 'item_specific') return

        setForm((prev) => {
            // If page_start is empty, this click sets it
            if (!prev.page_start) {
                return { ...prev, page_start: pageNum }
            }
            // If page_start is set but page_end isn't, this click sets page_end
            if (!prev.page_end) {
                // Guard: page_end should be >= page_start
                if (pageNum < prev.page_start) {
                    return { ...prev, page_start: pageNum, page_end: '' }
                }
                return { ...prev, page_end: pageNum }
            }
            // Both already set — clicking again starts a fresh range
            return { ...prev, page_start: pageNum, page_end: '' }
        })
    }

    // Thumbnail click ONLY navigates the main viewer. It does not touch the
    // start/end range — that's a separate, deliberate action on the big page.
    function handleThumbnailClick(pageNum) {
        setCurrentPage(pageNum)
    }

    function goToPage(delta) {
        setCurrentPage((p) => {
            const next = p + delta
            if (next < 1) return 1
            if (numPages && next > numPages) return numPages
            return next
        })
    }

    function handleFormChange(e) {
        setForm({ ...form, [e.target.name]: e.target.value })
    }

    function handleAddItem() {
        const baseFieldsMissing =
            !form.wootz_sku.trim() ||
            !form.wootz_item_desc.trim() ||
            !form.po_line_no.trim() ||
            !form.customer_part_no.trim() ||
            !form.customer_item_desc.trim() ||
            !form.qty_supplied

        const pageFieldsMissing =
            attestationMode === 'item_specific' &&
            (!form.page_start || !form.page_end)

        if (baseFieldsMissing || pageFieldsMissing) {
            alert("Please fill all required fields.")
            return
        }

        if (attestationMode === 'item_specific') {
            const newStart = parseInt(form.page_start, 10)
            const newEnd = parseInt(form.page_end, 10)

            // Guard: reject page numbers that don't exist in the PDF
            if (newStart < 1 || newEnd > numPages) {
                alert(`Pages must be between 1 and ${numPages}.`)
                setForm((prev) => ({ ...prev, page_start: '', page_end: '' }))
                return
            }

            if (newStart > newEnd) {
                alert("Page Start cannot be greater than Page End.")
                setForm((prev) => ({ ...prev, page_start: '', page_end: '' }))
                return
            }

            const overlapping = items.some((existing) => {
                const existingStart = parseInt(existing.page_start, 10)
                const existingEnd = parseInt(existing.page_end, 10)
                return newStart <= existingEnd && newEnd >= existingStart
            })

            if (overlapping) {
                alert("These pages overlap with another item already added. Each page can only belong to one item.")
                setForm((prev) => ({ ...prev, page_start: '', page_end: '' }))
                return
            }
        }

        setItems([...items, form])
        setForm(EMPTY_ITEM)
    }

    function handleRemoveItem(index) {
        setItems(items.filter((_, i) => i !== index))
    }

    function cleanItemsForSubmit() {
        return items.map((item) => ({
            ...item,
            qty_supplied: item.qty_supplied === '' ? null : parseFloat(item.qty_supplied),
            page_start: item.page_start === '' ? null : parseInt(item.page_start, 10),
            page_end: item.page_end === '' ? null : parseInt(item.page_end, 10)
        }))
    }

    async function handleSaveItems() {
        if (items.length === 0) {
            setError('Add at least one item before saving.')
            return
        }
        setSaving(true)
        setError('')
        try {
            await API.post(`/mtc/${mtcId}/items`, { items: cleanItemsForSubmit() })
            alert('Items saved.')
        } catch (err) {
            if (err.response?.status === 401) navigate('/login')
            else setError(err.response?.data?.detail || 'Failed to save items.')
        } finally {
            setSaving(false)
        }
    }

    function handleOpenConfirm() {
        if (items.length === 0) {
            setError('Add at least one item before generating.')
            return
        }
        if (!byName.trim()) {
            setError('Please enter the name for "Attested By" before generating.')
            return
        }
        setError('')
        setShowConfirmModal(true)
    }

    async function handleConfirmAttest() {
        setShowConfirmModal(false)
        setAttesting(true)
        setError('')
        try {
            await API.post(`/attest/${mtcId}`, {
                attestation_mode: attestationMode,
                items: cleanItemsForSubmit(),
                by_name: byName.trim()
            })
            alert('MTC endorsed successfully!')
            navigate(`/invoices/${mtc.invoice_id}`)
        } catch (err) {
            if (err.response?.status === 401) navigate('/login')
            else setError(err.response?.data?.detail || 'Endorsement failed.')
        } finally {
            setAttesting(false)
        }
    }

    if (attesting) {
        return (
            <div style={styles.processingScreen}>
                <div style={styles.spinner} />
                <p style={styles.processingText}>Generating endorsed certificate...</p>
                <p style={styles.processingSubtext}>This may take a moment — please don't close this tab.</p>
            </div>
        )
    }

    const isStartPage = form.page_start === currentPage
    const isEndPage = form.page_end === currentPage
    const currentInRange = form.page_start && form.page_end &&
        currentPage >= form.page_start && currentPage <= form.page_end

    return (
        <div style={styles.container}>

            {/* Header */}
            <div style={styles.header}>
                <button
                    style={styles.backBtn}
                    onClick={() => navigate(mtc ? `/invoices/${mtc.invoice_id}` : '/invoices')}
                >
                    ← Back
                </button>
                <h1 style={styles.title}>
                    {mtc ? `Invoice ${mtc.invoice?.invoice_no} — ${mtc.invoice?.customer_name}` : 'Loading...'}
                    {mtc && <span style={styles.subtitle}> · MTC-{String(mtc.id).padStart(3, '0')}</span>}
                </h1>
                <span style={mtc?.status === 'Attested' ? styles.badgeAttested : styles.badgePending}>
                    {mtc?.status || ''}
                </span>
            </div>

            <div style={styles.main}>

                {/* Left area — Document only wraps the two panels that actually render <Page> */}
                {pdfUrl ? (
                    <Document
                        file={pdfUrl}
                        onLoadSuccess={({ numPages }) => setNumPages(numPages)}
                    >
                        <div style={styles.documentInner}>

                            {/* Thumbnail sidebar */}
                            <div style={styles.thumbSidebar}>
                                <h3 style={styles.panelTitle}>Pages</h3>
                                <div style={styles.thumbList}>
                                    {Array.from({ length: numPages || 0 }, (_, i) => {
                                        const pageNum = i + 1
                                        const inRange = form.page_start && form.page_end &&
                                            pageNum >= form.page_start && pageNum <= form.page_end
                                        return (
                                            <Thumbnail
                                                key={pageNum}
                                                pageNumber={pageNum}
                                                isActive={currentPage === pageNum}
                                                isStart={form.page_start === pageNum}
                                                isEnd={form.page_end === pageNum}
                                                inRange={inRange}
                                                onClick={handleThumbnailClick}
                                            />
                                        )
                                    })}
                                </div>
                            </div>

                            {/* Single active page viewer */}
                            <div style={styles.pdfPanel} ref={panelRef}>
                                <div style={styles.pageNavRow}>
                                    <button
                                        style={styles.navBtn}
                                        onClick={() => goToPage(-1)}
                                        disabled={currentPage <= 1}
                                    >
                                        ← Prev
                                    </button>
                                    <span style={styles.pageIndicator}>
                                        Page {currentPage} of {numPages || '...'}
                                    </span>
                                    <button
                                        style={styles.navBtn}
                                        onClick={() => goToPage(1)}
                                        disabled={!numPages || currentPage >= numPages}
                                    >
                                        Next →
                                    </button>
                                </div>

                                <div
                                    style={{
                                        ...styles.pdfPageShadow,
                                        cursor: attestationMode === 'item_specific' ? 'pointer' : 'default',
                                        outline: (isStartPage || isEndPage) ? '3px solid #2563eb'
                                            : currentInRange ? '2px solid #93c5fd' : 'none'
                                    }}
                                    onClick={() => handlePageClick(currentPage)}
                                >
                                    <Page
                                        pageNumber={currentPage}
                                        width={pageWidth}
                                        renderTextLayer={false}
                                        renderAnnotationLayer={false}
                                    />
                                </div>
                                {(isStartPage || isEndPage) && (
                                    <p style={styles.pageHint}>
                                        {isStartPage && isEndPage ? 'Range start & end' : isStartPage ? 'Range start' : 'Range end'}
                                    </p>
                                )}
                                {attestationMode === 'item_specific' && !isStartPage && !isEndPage && (
                                    <p style={styles.pageHintMuted}>Click the page to set it as start/end of the item's range</p>
                                )}
                            </div>

                        </div>
                    </Document>
                ) : (
                    <p style={styles.message}>Loading PDF...</p>
                )}

                {/* Right area — Item entry form, deliberately outside <Document> since it has no <Page> */}
                <div style={styles.rightPanel}>

                    {/* Attestation mode toggle */}
                    <div style={styles.modeCard}>
                        <h3 style={styles.panelTitle}>Endorsement Mode</h3>
                        <label style={styles.radioLabel}>
                            <input
                                type="radio"
                                checked={attestationMode === 'item_specific'}
                                onChange={() => setAttestationMode('item_specific')}
                            />
                            Single-Item-Per-Page
                        </label>
                        <label style={styles.radioLabel}>
                            <input
                                type="radio"
                                checked={attestationMode === 'common_footer_only'}
                                onChange={() => setAttestationMode('common_footer_only')}
                            />
                            Multiple-Item-Per-Page
                        </label>
                    </div>
                    <div style={styles.modeCard}>
                        <h3 style={styles.panelTitle}>Endorsed By</h3>
                        <input
                            style={{ ...styles.input, maxWidth: '250px' }}
                            type="text"
                            placeholder="Enter name"
                            value={byName}
                            onChange={(e) => setByName(e.target.value)}
                            disabled={mtc?.status === 'Attested'}
                        />
                    </div>

                    {/* Add item form */}
                    <div style={styles.formCard}>
                        <h3 style={styles.panelTitle}>Add Item</h3>

                        <div style={styles.formGrid}>

                            <div>
                                <label style={styles.label}>PO Line Number</label>
                                <input
                                    style={styles.input}
                                    name="po_line_no"
                                    value={form.po_line_no}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            <div>
                                <label style={styles.label}>Customer Part Number</label>
                                <input
                                    style={styles.input}
                                    name="customer_part_no"
                                    value={form.customer_part_no}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            <div style={{ gridColumn: '1 / -1' }}>
                                <label style={styles.label}>Customer Item Description</label>
                                <textarea
                                    style={styles.input}
                                    name="customer_item_desc"
                                    value={form.customer_item_desc}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            <div>
                                <label style={styles.label}>Wootz SKU</label>
                                <input
                                    style={styles.input}
                                    name="wootz_sku"
                                    value={form.wootz_sku}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            <div>
                                <label style={styles.label}>Wootz Item Description</label>
                                <textarea
                                    style={styles.input}
                                    name="wootz_item_desc"
                                    value={form.wootz_item_desc}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            <div>
                                <label style={styles.label}>Heat Number</label>
                                <input
                                    style={styles.input}
                                    name="heat_no"
                                    value={form.heat_no}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            <div>
                                <label style={styles.label}>Lot Number</label>
                                <input
                                    style={styles.input}
                                    name="lot_no"
                                    value={form.lot_no}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            <div>
                                <label style={styles.label}>Quantity Supplied</label>
                                <input
                                    style={styles.input}
                                    type="number"
                                    name="qty_supplied"
                                    value={form.qty_supplied}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            <div>
                                <label style={styles.label}>Unit of Measure</label>
                                <input
                                    style={styles.input}
                                    name="uom"
                                    value={form.uom}
                                    onChange={handleFormChange}
                                    disabled={mtc?.status === 'Attested'}
                                />
                            </div>

                            {attestationMode === 'item_specific' && (
                                <>
                                    <div>
                                        <label style={styles.label}>Page Start</label>
                                        <input
                                            style={styles.input}
                                            type="number"
                                            name="page_start"
                                            value={form.page_start}
                                            onChange={handleFormChange}
                                            disabled={mtc?.status === 'Attested'}
                                        />
                                    </div>

                                    <div>
                                        <label style={styles.label}>Page End</label>
                                        <input
                                            style={styles.input}
                                            type="number"
                                            name="page_end"
                                            value={form.page_end}
                                            onChange={handleFormChange}
                                            disabled={mtc?.status === 'Attested'}
                                        />
                                    </div>
                                </>
                            )}

                        </div>

                        <button style={styles.addBtn} onClick={handleAddItem}>
                            + Add item to summary
                        </button>
                    </div>
                </div>

            </div>

            {/* Summary sheet — full width, below the 3-column layout */}
            <div style={styles.summaryCardOuter}>
                <div style={styles.summaryCard}>
                    <h3 style={styles.panelTitle}>Summary sheet preview</h3>

                    {items.length === 0 ? (
                        <p style={styles.message}>No items added yet.</p>
                    ) : (
                        <table style={styles.summaryTable}>
                            <thead>
                                <tr>
                                    <th style={styles.th}>SKU / desc</th>
                                    <th style={styles.th}>PO line</th>
                                    <th style={styles.th}>Heat / lot</th>
                                    <th style={styles.th}>Qty</th>
                                    {attestationMode === 'item_specific' && <th style={styles.th}>Pages</th>}
                                    <th style={styles.th}></th>
                                </tr>
                            </thead>
                            <tbody>
                                {items.map((item, index) => (
                                    <tr key={index}>
                                        <td style={styles.td}>{item.wootz_sku} — {item.wootz_item_desc}</td>
                                        <td style={styles.td}>{item.po_line_no}</td>
                                        <td style={styles.td}>{item.heat_no} / {item.lot_no}</td>
                                        <td style={styles.td}>{item.qty_supplied} {item.uom}</td>
                                        {attestationMode === 'item_specific' && (
                                            <td style={styles.td}>{item.page_start}–{item.page_end}</td>
                                        )}
                                        <td style={styles.td}>
                                            <button style={styles.removeBtn} onClick={() => handleRemoveItem(index)}>
                                                ✕
                                            </button>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}

                    {error && <p style={styles.error}>{error}</p>}

                    <div style={styles.actionRow}>
                        <button
                            style={{ ...styles.saveBtn, opacity: saving ? 0.7 : 1 }}
                            onClick={handleSaveItems}
                            disabled={saving || mtc?.status === 'Attested'}
                        >
                            {saving ? 'Saving...' : 'Save Items'}
                        </button>
                        <button
                            style={{ ...styles.attestBtn, opacity: mtc?.status === 'Attested' ? 0.5 : 1 }}
                            onClick={handleOpenConfirm}
                            disabled={mtc?.status === 'Attested'}
                        >
                            {mtc?.status === 'Attested' ? 'Already Endorsed' : 'Generate & Endorse'}
                        </button>
                    </div>
                </div>
            </div>

            {showConfirmModal && (
                <div style={styles.modalOverlay}>
                    <div style={styles.modalBox}>
                        <h2 style={styles.modalTitle}>Confirm Endorsement</h2>
                        <p style={styles.modalSubtext}>
                            Please review before generating the final certificate. This action cannot be undone.
                        </p>

                        <div style={styles.modalSection}>
                            <span style={styles.modalLabel}>Invoice</span>
                            <span style={styles.modalValue}>
                                {mtc?.invoice?.invoice_no} — {mtc?.invoice?.customer_name}
                            </span>
                        </div>

                        <div style={styles.modalSection}>
                            <span style={styles.modalLabel}>Endorsement Mode</span>
                            <span style={styles.modalValue}>
                                {attestationMode === 'item_specific' ? 'Single-Item-Per-Page' : 'Multi-Item-Per-Page'}
                            </span>
                        </div>

                        <div style={styles.modalSection}>
                            <span style={styles.modalLabel}>Endorsed By</span>
                            <span style={styles.modalValue}>{byName}</span>
                        </div>

                        <div style={styles.modalSection}>
                            <span style={styles.modalLabel}>Items ({items.length})</span>
                        </div>

                        <div style={styles.modalItemsScroll}>
                            <table style={styles.summaryTable}>
                                <thead>
                                    <tr>
                                        <th style={styles.th}>SKU / desc</th>
                                        <th style={styles.th}>PO line</th>
                                        <th style={styles.th}>Heat / lot</th>
                                        <th style={styles.th}>Qty</th>
                                        {attestationMode === 'item_specific' && <th style={styles.th}>Pages</th>}
                                    </tr>
                                </thead>
                                <tbody>
                                    {items.map((item, index) => (
                                        <tr key={index}>
                                            <td style={styles.td}>{item.wootz_sku} — {item.wootz_item_desc}</td>
                                            <td style={styles.td}>{item.po_line_no}</td>
                                            <td style={styles.td}>{item.heat_no} / {item.lot_no}</td>
                                            <td style={styles.td}>{item.qty_supplied} {item.uom}</td>
                                            {attestationMode === 'item_specific' && (
                                                <td style={styles.td}>{item.page_start}–{item.page_end}</td>
                                            )}
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>

                        <div style={styles.modalActions}>
                            <button style={styles.modalCancelBtn} onClick={() => setShowConfirmModal(false)}>
                                Cancel
                            </button>
                            <button style={styles.modalConfirmBtn} onClick={handleConfirmAttest}>
                                Confirm & Endorse
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

const styles = {
    container: { minHeight: '100vh', background: '#f5f5f5' },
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
    title: { fontSize: '16px', fontWeight: '600', color: '#1a1a1a' },
    subtitle: { color: '#888', fontWeight: '400' },
    badgePending: {
        padding: '4px 10px', borderRadius: '20px', background: '#fef9c3',
        color: '#854d0e', fontSize: '12px', fontWeight: '500'
    },
    badgeAttested: {
        padding: '4px 10px', borderRadius: '20px', background: '#dcfce7',
        color: '#166534', fontSize: '12px', fontWeight: '500'
    },
    label: {
        display: 'block',
        marginBottom: '6px',
        fontSize: '12px',
        fontWeight: '600',
        color: '#555'
    },

    // Top-level: [ document-area | form-area ]. Document only wraps the document-area's inner flex.
    main: {
        display: 'grid',
        gridTemplateColumns: 'minmax(0, 1.6fr) minmax(0, 1fr)',
        gap: '20px',
        padding: '20px',
        alignItems: 'flex-start'
    },

    // Inner flex inside <Document>: thumbnail sidebar + single-page viewer
    documentInner: {
        display: 'flex',
        gap: '20px',
        alignItems: 'flex-start'
    },

    thumbSidebar: {
        flexShrink: 0,
        width: '170px',
        background: '#fff',
        borderRadius: '12px',
        padding: '16px 12px',
        boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
        position: 'sticky',
        top: '20px',
        maxHeight: 'calc(100vh - 100px)',
        display: 'flex',
        flexDirection: 'column'
    },
    thumbList: {
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column',
        gap: '10px',
        paddingRight: '4px'
    },
    thumbWrapper: {
        borderRadius: '6px',
        padding: '4px',
        cursor: 'pointer',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        transition: 'outline 0.15s ease'
    },
    thumbPlaceholder: {
        width: '110px',
        height: '150px',
        background: '#f0f0f0',
        borderRadius: '4px'
    },
    thumbLabel: { fontSize: '10px', color: '#888', marginTop: '4px' },

    pdfPanel: {
        flex: 1,
        minWidth: 0,
        background: '#fff',
        borderRadius: '12px',
        padding: '20px',
        boxShadow: '0 2px 12px rgba(0,0,0,0.08)',
        position: 'sticky',
        top: '20px',
        maxHeight: 'calc(100vh - 100px)',
        overflowY: 'auto',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center'
    },
    pageNavRow: {
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        width: '100%',
        marginBottom: '14px'
    },
    navBtn: {
        padding: '6px 14px',
        borderRadius: '8px',
        border: '1px solid #ddd',
        background: '#fff',
        cursor: 'pointer',
        fontSize: '13px',
        color: '#333'
    },
    pageIndicator: { fontSize: '13px', color: '#555', fontWeight: '600' },
    pdfPageShadow: { background: '#fff', boxShadow: '0 4px 12px rgba(0,0,0,0.15)', padding: '8px' },
    pageHint: { fontSize: '12px', color: '#2563eb', fontWeight: '600', marginTop: '10px' },
    pageHintMuted: { fontSize: '12px', color: '#aaa', marginTop: '10px' },

    panelTitle: { fontSize: '14px', fontWeight: '600', color: '#1a1a1a', margin: '0 0 12px 0' },
    message: { color: '#888', textAlign: 'center', padding: '20px 0' },

    rightPanel: { display: 'flex', flexDirection: 'column', gap: '16px' },
    modeCard: {
        background: '#fff', borderRadius: '12px', padding: '16px 20px',
        boxShadow: '0 2px 12px rgba(0,0,0,0.08)', display: 'flex', gap: '20px', alignItems: 'center', flexWrap: 'wrap'
    },
    radioLabel: { display: 'flex', alignItems: 'center', gap: '6px', fontSize: '14px', color: '#333', cursor: 'pointer' },
    formCard: { background: '#fff', borderRadius: '12px', padding: '20px', boxShadow: '0 2px 12px rgba(0,0,0,0.08)' },
    formGrid: { display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '10px', marginBottom: '14px' },
    input: {
        padding: '10px 12px', borderRadius: '8px', border: '1px solid #e5e7eb',
        fontSize: '13px', outline: 'none', width: '100%', boxSizing: 'border-box'
    },
    addBtn: {
        width: '100%', padding: '12px', borderRadius: '8px', border: 'none',
        background: '#1a1a1a', color: '#fff', fontSize: '14px', fontWeight: '600', cursor: 'pointer'
    },

    summaryCardOuter: { padding: '0 20px 20px 20px' },
    summaryCard: { background: '#fff', borderRadius: '12px', padding: '20px', boxShadow: '0 2px 12px rgba(0,0,0,0.08)' },
    summaryTable: { width: '100%', borderCollapse: 'collapse', marginBottom: '12px' },
    th: { textAlign: 'left', padding: '8px 6px', fontSize: '11px', color: '#888', borderBottom: '2px solid #f0f0f0' },
    td: { padding: '8px 6px', fontSize: '12px', color: '#333', borderBottom: '1px solid #f5f5f5' },
    removeBtn: { border: 'none', background: 'none', color: '#dc2626', cursor: 'pointer', fontSize: '14px' },
    error: { color: 'red', fontSize: '13px', marginBottom: '10px' },
    actionRow: { display: 'flex', gap: '10px' },
    saveBtn: {
        flex: 1, padding: '12px', borderRadius: '8px', border: '1px solid #ddd',
        background: '#fff', color: '#333', fontSize: '14px', fontWeight: '600', cursor: 'pointer'
    },
    attestBtn: {
        flex: 1, padding: '12px', borderRadius: '8px', border: 'none',
        background: '#2563eb', color: '#fff', fontSize: '14px', fontWeight: '700', cursor: 'pointer'
    },
    processingScreen: {
        height: '100vh', display: 'flex', flexDirection: 'column',
        alignItems: 'center', justifyContent: 'center', gap: '16px', background: '#f5f5f5'
    },
    spinner: {
        width: '40px', height: '40px', border: '4px solid #e5e7eb',
        borderTopColor: '#2563eb', borderRadius: '50%',
        animation: 'spin 0.8s linear infinite'
    },
    processingText: { fontSize: '16px', fontWeight: '600', color: '#1a1a1a' },
    processingSubtext: { fontSize: '13px', color: '#888' },
    modalOverlay: {
        position: 'fixed',
        top: 0, left: 0, right: 0, bottom: 0,
        background: 'rgba(0,0,0,0.5)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 1000
    },
    modalBox: {
        background: '#fff',
        borderRadius: '12px',
        padding: '28px',
        width: '600px',
        maxWidth: '90vw',
        maxHeight: '85vh',
        overflowY: 'auto',
        boxShadow: '0 10px 40px rgba(0,0,0,0.2)'
    },
    modalTitle: { fontSize: '18px', fontWeight: '700', color: '#1a1a1a', margin: '0 0 6px 0' },
    modalSubtext: { fontSize: '13px', color: '#888', margin: '0 0 20px 0' },
    modalSection: {
        display: 'flex',
        justifyContent: 'space-between',
        padding: '8px 0',
        borderBottom: '1px solid #f0f0f0'
    },
    modalLabel: { fontSize: '12px', color: '#888', fontWeight: '600' },
    modalValue: { fontSize: '13px', color: '#1a1a1a', fontWeight: '500' },
    modalItemsScroll: { maxHeight: '200px', overflowY: 'auto', margin: '10px 0 20px 0' },
    modalActions: { display: 'flex', gap: '10px', marginTop: '10px' },
    modalCancelBtn: {
        flex: 1, padding: '12px', borderRadius: '8px', border: '1px solid #ddd',
        background: '#fff', color: '#333', fontSize: '14px', fontWeight: '600', cursor: 'pointer'
    },
    modalConfirmBtn: {
        flex: 1, padding: '12px', borderRadius: '8px', border: 'none',
        background: '#2563eb', color: '#fff', fontSize: '14px', fontWeight: '700', cursor: 'pointer'
    }
}