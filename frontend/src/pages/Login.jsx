/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/pages/Login.jsx
 *
 * Descripción:
 * Pantalla de inicio de sesión para ADMIN, VECINO y GARITA.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
import { useState } from "react"
import { useNavigate } from "react-router-dom"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { FaShieldAlt, FaLock, FaEnvelope, FaSpinner } from "react-icons/fa"
import { loginPorRol, ROLE_PATHS } from "../config/api"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { guardarSesion } from "../utils/auth"


// COMPONENTE/FUNCIÓN Login: controla una parte visual o lógica de la interfaz.
function Login() {
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [correo, setCorreo] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [password, setPassword] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [mensaje, setMensaje] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [cargando, setCargando] = useState(false)
  const navigate = useNavigate()


// FUNCIÓN/VARIABLE iniciarSesion: maneja estado, eventos, llamadas API o datos de la pantalla.
  const iniciarSesion = async (e) => {
    e.preventDefault()
    setMensaje("")

    if (!correo.trim() || !password.trim()) {
      setMensaje("Todos los campos son obligatorios")
      return
    }

    try {
      setCargando(true)
      const data = await loginPorRol(correo.trim().toLowerCase(), password)
      guardarSesion(data)
      navigate(ROLE_PATHS[data.rol] || "/")
    } catch (error) {
      setMensaje(error.message || "Correo o contraseña incorrectos")
    } finally {
      setCargando(false)
    }
  }

// RENDER: estructura visual que se muestra al usuario.
  return (
    <main className="relative min-h-screen overflow-hidden bg-gradient-to-br from-slate-950 via-emerald-950 to-slate-900">
      <div className="absolute left-[-10%] top-[-20%] h-[32rem] w-[32rem] rounded-full bg-emerald-500/20 blur-3xl" />
      <div className="absolute bottom-[-15%] right-[-10%] h-[32rem] w-[32rem] rounded-full bg-green-400/10 blur-3xl" />
      <div className="absolute left-[35%] top-[25%] h-72 w-72 rounded-full bg-indigo-500/10 blur-3xl" />
      <section className="relative z-10 flex min-h-screen animate-[fadeIn_.7s_ease] items-center justify-center">
        <div className="grid w-full max-w-5xl overflow-hidden rounded-[2.5rem] border border-white/10 bg-white/95 backdrop-blur-xl shadow-[0_25px_80px_rgba(0,0,0,0.55)] transition duration-500 hover:scale-[1.01] lg:grid-cols-2">
          <div className="relative hidden bg-slate-950 p-10 text-white lg:block">
            <div className="absolute inset-0 bg-[linear-gradient(135deg,rgba(5,150,105,.65),rgba(15,23,42,.95))]" />
            <div className="relative z-10 flex h-full flex-col justify-between">
              <div>
                <div className="mb-8 grid h-16 w-16 place-items-center rounded-3xl bg-white/15 text-3xl backdrop-blur">
                  <FaShieldAlt />
                </div>
                <h1 className="text-5xl font-black leading-tight">Control de ingreso residencial</h1>
                <p className="mt-5 text-lg text-emerald-100">Acceso seguro para administración, vecinos y agentes de garita.</p>
              </div>
              
            </div>
          </div>

          <div className="p-8 sm:p-12">
            <div className="mx-auto mb-8 grid h-20 w-20 place-items-center rounded-3xl bg-emerald-700 text-4xl text-white shadow-xl shadow-blue-900/30 lg:hidden">
              <FaShieldAlt />
            </div>

            <h2 className="text-center text-3xl font-black text-slate-900">Iniciar sesión</h2>
            
            <form onSubmit={iniciarSesion} className="mt-8 space-y-5">
              <label className="block">
                <span className="mb-2 block font-bold text-slate-700">Correo electrónico</span>
                <div className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 focus-within:ring-2 focus-within:ring-emerald-600">
                  <FaEnvelope className="text-slate-400" />
                  <input
                    type="email"
                    value={correo}
                    onChange={(e) => setCorreo(e.target.value)}
                    placeholder="Correo electrónico"
                    className="w-full bg-transparent outline-none"
                  />
                </div>
              </label>

              <label className="block">
                <span className="mb-2 block font-bold text-slate-700">Contraseña</span>
                <div className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 focus-within:ring-2 focus-within:ring-emerald-600"> 
                  <FaLock className="text-slate-400" />
                  <input
                    type="password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="********"
                    className="w-full bg-transparent outline-none"
                  />
                </div>
              </label>

              {mensaje && <p className="rounded-2xl bg-red-50 px-4 py-3 text-center font-bold text-red-700">{mensaje}</p>}

              <button
                disabled={cargando}
                className="flex w-full items-center justify-center gap-3 rounded-2xl bg-gradient-to-r from-emerald-700 to-green-500 py-4 font-black text-white shadow-2xl shadow-blue-900/40 transition duration-300 hover:-translate-y-1 hover:shadow-cyan-500/30 disabled:opacity-70"
              >
                {cargando && <FaSpinner className="animate-spin" />}
                {cargando ? "Validando..." : "Ingresar"}
              </button>
            </form>
          </div>
        </div>
      </section>
    </main>
  )
}

export default Login
