/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/components/Navbar.jsx
 *
 * Descripción:
 * Barra superior con información de sesión y botón de cierre.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { Link, useLocation, useNavigate } from "react-router-dom"
import { FaShieldAlt, FaSignOutAlt } from "react-icons/fa"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { cerrarSesion, obtenerSesion } from "../utils/auth"


// COMPONENTE/FUNCIÓN roleFromPath: controla una parte visual o lógica de la interfaz.
function roleFromPath(pathname) {
  if (pathname.startsWith("/admin")) return "ADMIN"
  if (pathname.startsWith("/vecino")) return "VECINO"
  if (pathname.startsWith("/garita")) return "AGENTE"
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  return localStorage.getItem("garita_active_role") || "AGENTE"
}


// COMPONENTE/FUNCIÓN Navbar: controla una parte visual o lógica de la interfaz.
function Navbar() {
  const navigate = useNavigate()
  const location = useLocation()
  const rolActual = roleFromPath(location.pathname)
  obtenerSesion(rolActual)


// FUNCIÓN/VARIABLE salir: maneja estado, eventos, llamadas API o datos de la pantalla.
  const salir = () => {
    cerrarSesion(rolActual)
    navigate("/")
  }

  const rutaActual = rolActual === "ADMIN" ? "/admin" : rolActual === "VECINO" ? "/vecino" : "/garita"
  const textoRol = rolActual === "ADMIN" ? "Administración" : rolActual === "VECINO" ? "Vecino" : "Garita"

// RENDER: estructura visual que se muestra al usuario.
  return (
    <nav className="sticky top-0 z-40 border-b border-white/10 bg-slate-950/95 backdrop-blur-xl text-white shadow-xl">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4">
        <Link to={rutaActual} className="flex items-center gap-3">
          <div className="grid h-11 w-11 place-items-center rounded-2xl bg-emerald-600 shadow-lg shadow-emerald-900/40">
            <FaShieldAlt />
          </div>
          <div>
            <h1 className="text-xl font-black leading-none">Proyecto Garita</h1>
            <p className="text-xs text-slate-300">Panel {textoRol}</p>
          </div>
        </Link>

        <div className="flex items-center gap-3 transition hover:opacity-90">
          <div className="hidden rounded-2xl border border-white/10 bg-white/10 px-4 py-2 text-sm backdrop-blur md:block">
            <span className="text-slate-300">Sesión:</span> <b>{textoRol}</b>
          </div>
          <button
            onClick={salir}
            className="flex items-center gap-2 rounded-2xl bg-gradient-to-r from-red-600 to-rose-500 px-4 py-2 font-semibold text-white shadow-lg shadow-red-950/30 transition duration-300 hover:-translate-y-1 hover:shadow-red-500/30"
          >
            <FaSignOutAlt />
            Cerrar sesión
          </button>
        </div>
      </div>
    </nav>
  )
}

export default Navbar
