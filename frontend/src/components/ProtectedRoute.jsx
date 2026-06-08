/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/components/ProtectedRoute.jsx
 *
 * Descripción:
 * Componente que bloquea páginas si no hay sesión o rol correcto.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { Navigate } from "react-router-dom"
import { obtenerSesion } from "../utils/auth"


// COMPONENTE/FUNCIÓN ProtectedRoute: controla una parte visual o lógica de la interfaz.
function ProtectedRoute({ role, children }) {
  const { token, rol } = obtenerSesion(role)

  if (!token || !rol) {
    return <Navigate to="/" replace />
  }

  if (role && rol !== role) {
    return <Navigate to="/" replace />
  }

// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  localStorage.setItem("garita_active_role", role || rol)

  return children
}

export default ProtectedRoute
