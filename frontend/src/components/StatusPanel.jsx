/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/components/StatusPanel.jsx
 *
 * Descripción:
 * Componente visual para mostrar estado, errores o resultados.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
import { useEffect, useState } from "react"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { FaDatabase, FaServer, FaWifi } from "react-icons/fa"
import { API_URLS } from "../config/api"

const services = [
  { name: "Backend Administración", url: API_URLS.ADMIN, icon: FaServer },
  { name: "Backend Vecino", url: API_URLS.VECINO, icon: FaServer },
  { name: "Backend Garita", url: API_URLS.AGENTE, icon: FaServer }
]


// COMPONENTE/FUNCIÓN StatusBadge: controla una parte visual o lógica de la interfaz.
function StatusBadge({ ok }) {
// RENDER: estructura visual que se muestra al usuario.
  return (
    <span className={`rounded-full px-3 py-1 text-xs font-bold ${ok ? "bg-green-100 text-green-700" : "bg-red-100 text-red-700"}`}>
      {ok ? "activo" : "sin conexión"}
    </span>
  )
}


// COMPONENTE/FUNCIÓN StatusPanel: controla una parte visual o lógica de la interfaz.
function StatusPanel() {
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [estado, setEstado] = useState({})
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [cargando, setCargando] = useState(true)


// FUNCIÓN/VARIABLE revisar: maneja estado, eventos, llamadas API o datos de la pantalla.
  const revisar = async () => {
    setCargando(true)
    const resultado = {}

    await Promise.all(
      services.map(async (service) => {
        try {
// LLAMADA API: comunicación con uno de los backends del sistema.
          const res = await fetch(`${service.url}/`, { cache: "no-store" })
          resultado[service.name] = res.ok
        } catch {
          resultado[service.name] = false
        }
      })
    )

    setEstado(resultado)
    setCargando(false)
  }

// EFECTO: ejecuta lógica automática al cargar o actualizar el componente.
  useEffect(() => {
    revisar()
  }, [])

// RENDER: estructura visual que se muestra al usuario.
  return (
    <section className="rounded-3xl border border-white/70 bg-white/90 p-6 shadow-xl shadow-slate-200/70 backdrop-blur">
      <div className="mb-5 flex items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-black text-slate-900">Estado del sistema</h2>
          <p className="text-sm text-slate-500">Conexión entre frontend, APIs y servicios del proyecto.</p>
        </div>
        <button onClick={revisar} className="rounded-2xl bg-emerald-700 px-4 py-2 text-sm font-bold text-white transition hover:bg-emerald-600">
          Revisar
        </button>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        {services.map((service) => {
          const Icon = service.icon
          const ok = !!estado[service.name]
// RENDER: estructura visual que se muestra al usuario.
          return (
            <div key={service.name} className="rounded-3xl border border-slate-200 bg-slate-50 p-5">
              <div className="mb-3 flex items-center justify-between">
                <div className={`grid h-12 w-12 place-items-center rounded-2xl ${ok ? "bg-green-600" : "bg-red-600"} text-white`}>
                  <Icon />
                </div>
                <StatusBadge ok={ok} />
              </div>
              <h3 className="font-black text-slate-900">{service.name}</h3>
              <p className="mt-1 text-sm text-slate-500">{service.url}</p>
            </div>
          )
        })}
      </div>

      <div className="mt-4 flex items-center gap-2 rounded-2xl bg-emerald-50 px-4 py-3 text-sm text-emerald-900">
        <FaWifi />
        {cargando ? "Revisando conexión..." : "Revisión terminada. Si aparece sin conexión, revisa Docker y CORS."}
      </div>
    </section>
  )
}

export default StatusPanel
