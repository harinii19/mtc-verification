// import { useEffect, useState } from 'react'
// import { useNavigate } from 'react-router-dom'
// import API from '../api'

// export default function Dashboard() {
//   const [mtcs, setMtcs] = useState([])
//   const [loading, setLoading] = useState(true)
//   const [uploading, setUploading] = useState(false)
//   const navigate = useNavigate()

//   useEffect(() => {
//     fetchPending()
//   }, [])

//   async function fetchPending() {
//     try {
//       const res = await API.get('/mtc/pending')
//       setMtcs(res.data)
//     } catch (err) {
//       if (err.response?.status === 401) navigate('/login')
//     } finally {
//       setLoading(false)
//     }
//   }

//   async function handleUpload(e) {
//     const files = Array.from(e.target.files)
//     if (files.length === 0) return

//     setUploading(true)
//     let successCount = 0
//     let failCount = 0

//     for (const file of files) {
//       try {
//         const formData = new FormData()
//         formData.append('file', file)
//         await API.post('/mtc/upload', formData, {
//           headers: { 'Content-Type': 'multipart/form-data' }
//         })
//         successCount++
//       } catch (err) {
//         failCount++
//       }
//     }

//     setUploading(false)

//     if (failCount === 0) {
//       alert(`${successCount} file(s) uploaded successfully!`)
//     } else {
//       alert(`${successCount} uploaded, ${failCount} failed. Only PDF files are allowed.`)
//     }

//     e.target.value = ''
//     fetchPending()
//   }

//   async function handleClose(mtcId) {
//     const confirm = window.confirm('Are you sure you want to close this MTC? It will be removed from the pending list.')
//     if (!confirm) return

//     try {
//       await API.post(`/mtc/${mtcId}/close`)
//       alert('MTC closed successfully!')
//       fetchPending()
//     } catch (err) {
//       alert(err.response?.data?.detail || 'Failed to close MTC')
//     }
//   }

//   function handleLogout() {
//     localStorage.removeItem('token')
//     navigate('/login')
//   }

//   return (
//     <div style={styles.container}>

//       {/* Header */}
//       <div style={styles.header}>
//         <h1 style={styles.title}>Wootz MTC Verification</h1>
//         <button style={styles.logoutBtn} onClick={handleLogout}>
//           Logout
//         </button>
//       </div>

//       {/* Content */}
//       <div style={styles.content}>

//         <div style={styles.sectionHeader}>
//           <h2 style={styles.sectionTitle}>Pending MTCs</h2>

//           <input
//             type="file"
//             id="fileUpload"
//             accept="application/pdf"
//             multiple
//             style={{ display: 'none' }}
//             onChange={handleUpload}
//           />

//           <button
//             style={styles.uploadBtn}
//             onClick={() => document.getElementById('fileUpload').click()}
//             disabled={uploading}
//           >
//             {uploading ? 'Uploading...' : '+ Upload MTC'}
//           </button>
//         </div>

//         {loading ? (
//           <p style={styles.message}>Loading...</p>
//         ) : mtcs.length === 0 ? (
//           <p style={styles.message}>No pending MTCs found.</p>
//         ) : (
//           <table style={styles.table}>
//             <thead>
//               <tr>
//                 <th style={styles.th}>#</th>
//                 <th style={styles.th}>Filename</th>
//                 <th style={styles.th}>Uploaded At</th>
//                 <th style={styles.th}>Status</th>
//                 <th style={styles.th}>Actions</th>
//               </tr>
//             </thead>
//             <tbody>
//               {mtcs.map((mtc) => (
//                 <tr key={mtc.id} style={styles.tr}>
//                   <td style={styles.td}>{mtc.id}</td>
//                   <td style={styles.td}>{mtc.original_filename}</td>
//                   <td style={styles.td}>
//                     {new Date(mtc.pulled_at).toLocaleDateString()}
//                   </td>
//                   <td style={styles.td}>
//                     <span style={styles.badge}>{mtc.status}</span>
//                   </td>
//                   <td style={styles.td}>
//                     <div style={styles.actions}>
//                       <button
//                         style={styles.viewBtn}
//                         onClick={() => navigate(`/mtc/${mtc.id}`)}
//                       >
//                         View & Attest
//                       </button>
//                       <button
//                         style={styles.closeBtn}
//                         onClick={() => handleClose(mtc.id)}
//                       >
//                         Close
//                       </button>
//                     </div>
//                   </td>
//                 </tr>
//               ))}
//             </tbody>
//           </table>
//         )}
//       </div>
//     </div>
//   )
// }

// const styles = {
//   container: {
//     minHeight: '100vh',
//     background: '#f5f5f5'
//   },
//   header: {
//     background: '#fff',
//     padding: '16px 32px',
//     display: 'flex',
//     justifyContent: 'space-between',
//     alignItems: 'center',
//     boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
//   },
//   title: {
//     fontSize: '20px',
//     fontWeight: '600',
//     color: '#1a1a1a'
//   },
//   logoutBtn: {
//     padding: '8px 16px',
//     borderRadius: '8px',
//     border: '1px solid #ddd',
//     background: '#fff',
//     cursor: 'pointer',
//     fontSize: '14px',
//     color: '#555'
//   },
//   content: {
//     maxWidth: '900px',
//     margin: '40px auto',
//     background: '#fff',
//     borderRadius: '12px',
//     padding: '32px',
//     boxShadow: '0 2px 12px rgba(0,0,0,0.08)'
//   },
//   sectionHeader: {
//     display: 'flex',
//     justifyContent: 'space-between',
//     alignItems: 'center',
//     marginBottom: '24px'
//   },
//   sectionTitle: {
//     fontSize: '18px',
//     fontWeight: '600',
//     color: '#1a1a1a'
//   },
//   uploadBtn: {
//     padding: '9px 18px',
//     borderRadius: '8px',
//     border: 'none',
//     background: '#16a34a',
//     color: '#fff',
//     fontSize: '14px',
//     fontWeight: '600',
//     cursor: 'pointer'
//   },
//   message: {
//     color: '#888',
//     textAlign: 'center',
//     padding: '40px 0'
//   },
//   table: {
//     width: '100%',
//     borderCollapse: 'collapse'
//   },
//   th: {
//     textAlign: 'left',
//     padding: '12px 16px',
//     borderBottom: '2px solid #f0f0f0',
//     fontSize: '13px',
//     color: '#888',
//     fontWeight: '600',
//     textTransform: 'uppercase'
//   },
//   tr: {
//     borderBottom: '1px solid #f5f5f5'
//   },
//   td: {
//     padding: '14px 16px',
//     fontSize: '14px',
//     color: '#333'
//   },
//   badge: {
//     padding: '4px 10px',
//     borderRadius: '20px',
//     background: '#fef9c3',
//     color: '#854d0e',
//     fontSize: '12px',
//     fontWeight: '500'
//   },
//   actions: {
//     display: 'flex',
//     gap: '8px'
//   },
//   viewBtn: {
//     padding: '7px 14px',
//     borderRadius: '6px',
//     border: 'none',
//     background: '#2563eb',
//     color: '#fff',
//     fontSize: '13px',
//     cursor: 'pointer',
//     fontWeight: '500'
//   },
//   closeBtn: {
//     padding: '7px 14px',
//     borderRadius: '6px',
//     border: 'none',
//     background: '#ef4444',
//     color: '#fff',
//     fontSize: '13px',
//     cursor: 'pointer',
//     fontWeight: '500'
//   }
// }

// Dashboard.jsx
import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import API from '../api'

export default function Dashboard() {
  const [mtcs, setMtcs] = useState([])
  const [loading, setLoading] = useState(true)
  const [uploading, setUploading] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    fetchPending()
  }, [])

  async function fetchPending() {
    try {
      const res = await API.get('/mtc/pending')
      setMtcs(res.data)
    } catch (err) {
      if (err.response?.status === 401) navigate('/login')
    } finally {
      setLoading(false)
    }
  }

  async function handleUpload(e) {
    const files = Array.from(e.target.files)
    if (files.length === 0) return

    setUploading(true)
    let successCount = 0
    let failCount = 0

    for (const file of files) {
      try {
        const formData = new FormData()
        formData.append('file', file)
        await API.post('/mtc/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
        successCount++
      } catch (err) {
        failCount++
      }
    }

    setUploading(false)

    if (failCount === 0) {
      alert(`${successCount} file(s) uploaded successfully!`)
    } else {
      alert(`${successCount} uploaded, ${failCount} failed. Only PDF files are allowed.`)
    }

    e.target.value = ''
    fetchPending()
  }

  function handleLogout() {
    localStorage.removeItem('token')
    navigate('/login')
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
          <h2 style={styles.sectionTitle}>Pending MTCs</h2>

          <input
            type="file"
            id="fileUpload"
            accept="application/pdf"
            multiple
            style={{ display: 'none' }}
            onChange={handleUpload}
          />

          <button
            style={styles.uploadBtn}
            onClick={() => document.getElementById('fileUpload').click()}
            disabled={uploading}
          >
            {uploading ? 'Uploading...' : '+ Upload MTC'}
          </button>
        </div>

        {loading ? (
          <p style={styles.message}>Loading...</p>
        ) : mtcs.length === 0 ? (
          <p style={styles.message}>No pending MTCs found.</p>
        ) : (
          <table style={styles.table}>
            <thead>
              <tr>
                <th style={styles.th}>#</th>
                <th style={styles.th}>Filename</th>
                <th style={styles.th}>Uploaded At</th>
                <th style={styles.th}>Status</th>
                <th style={styles.th}>Action</th>
              </tr>
            </thead>
            <tbody>
              {mtcs.map((mtc) => (
                <tr key={mtc.id} style={styles.tr}>
                  <td style={styles.td}>{mtc.id}</td>
                  <td style={styles.td}>{mtc.original_filename}</td>
                  <td style={styles.td}>
                    {new Date(mtc.pulled_at).toLocaleDateString()}
                  </td>
                  <td style={styles.td}>
                    <span style={styles.badge}>{mtc.status}</span>
                  </td>
                  <td style={styles.td}>
                    <button
                      style={styles.viewBtn}
                      onClick={() => navigate(`/mtc/${mtc.id}`)}
                    >
                      View & Attest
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
  badge: {
  padding: '4px 10px',
  borderRadius: '20px',
  background: '#fef9c3',
  color: '#854d0e',
  fontSize: '12px',
  fontWeight: '500'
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
    maxWidth: '900px',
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
    marginBottom: '24px'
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