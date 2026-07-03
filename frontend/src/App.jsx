import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Login from './pages/Login'
import InvoiceList from './pages/InvoiceList'
import CreateInvoice from './pages/CreateInvoice'
import InvoiceDetail from './pages/InvoiceDetail'
import ItemEntry from './pages/ItemEntry'
import ProtectedRoute from './ProtectedRoute'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Navigate to="/login" />} />
        <Route path="/login" element={<Login />} />

        <Route
          path="/invoices"
          element={<ProtectedRoute><InvoiceList /></ProtectedRoute>}
        />
        <Route
          path="/invoices/new"
          element={<ProtectedRoute><CreateInvoice /></ProtectedRoute>}
        />
        <Route
          path="/invoices/:invoiceId"
          element={<ProtectedRoute><InvoiceDetail /></ProtectedRoute>}
        />
        <Route
          path="/mtc/:mtcId"
          element={<ProtectedRoute><ItemEntry /></ProtectedRoute>}
        />

        {/* Verify page goes here later — public, no ProtectedRoute wrapper */}
      </Routes>
    </BrowserRouter>
  )
}

export default App