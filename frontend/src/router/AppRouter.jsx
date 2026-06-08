/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/router/AppRouter.jsx
 *
 * Descripción:
 * Definición de rutas React y protección por rol.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom"
import Login from "../pages/Login"
import AdminDashboard from "../pages/AdminDashboard"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import VecinoDashboard from "../pages/VecinoDashboard"
import GaritaDashboard from "../pages/GaritaDashboard"
import ProtectedRoute from "../components/ProtectedRoute"


// COMPONENTE/FUNCIÓN AppRouter: controla una parte visual o lógica de la interfaz.
function AppRouter() {
// RENDER: estructura visual que se muestra al usuario.
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/admin" element={<ProtectedRoute role="ADMIN"><AdminDashboard /></ProtectedRoute>} />
        <Route path="/vecino" element={<ProtectedRoute role="VECINO"><VecinoDashboard /></ProtectedRoute>} />
        <Route path="/garita" element={<ProtectedRoute role="AGENTE"><GaritaDashboard /></ProtectedRoute>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}

export default AppRouter
