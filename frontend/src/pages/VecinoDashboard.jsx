/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/pages/VecinoDashboard.jsx
 *
 * Descripción:
 * Panel vecino para crear prerregistros, confirmar códigos e historial.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
import { useState } from "react"
import Navbar from "../components/Navbar"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import StatusPanel from "../components/StatusPanel"
import { API_URLS, apiRequest, mensajeSimple, errorSimple } from "../config/api"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { FaCheckCircle, FaQrcode } from "react-icons/fa"

const formInicial = {
  vivienda_id: "",
  residente_id: "",
  nombre: "",
  dpi: "",
  pasaporte: "",
  telefono: "",
  correo: "",
  placa: "",
  fecha_visita: ""
}

const confirmacionInicial = {
  preregistro_id: "",
  correo_residente: "",
  codigo_confirmacion: "",
  confirmar: true
}


// COMPONENTE/FUNCIÓN VecinoDashboard: controla una parte visual o lógica de la interfaz.
function VecinoDashboard() {
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [form, setForm] = useState(formInicial)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [confirmacion, setConfirmacion] = useState(confirmacionInicial)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [resultado, setResultado] = useState(null)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [error, setError] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [solicitudes, setSolicitudes] = useState([])
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [solicitudActiva, setSolicitudActiva] = useState(null)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [respuestaManual, setRespuestaManual] = useState({ nombre_residente: "", correo_residente: "" })


// FUNCIÓN/VARIABLE change: maneja estado, eventos, llamadas API o datos de la pantalla.
  const change = (e) => setForm({ ...form, [e.target.name]: e.target.value })

// FUNCIÓN/VARIABLE changeConf: maneja estado, eventos, llamadas API o datos de la pantalla.
  const changeConf = (e) => setConfirmacion({ ...confirmacion, [e.target.name]: e.target.value })


// FUNCIÓN/VARIABLE mostrarOk: maneja estado, eventos, llamadas API o datos de la pantalla.
  const mostrarOk = (data, fallback) => setResultado(mensajeSimple(data, fallback))


// FUNCIÓN/VARIABLE crearPreregistro: maneja estado, eventos, llamadas API o datos de la pantalla.
  const crearPreregistro = async (e) => {
    e.preventDefault()
    setError("")
    setResultado(null)

    try {
      const payload = {
        vivienda_id: Number(form.vivienda_id),
        residente_id: form.residente_id ? Number(form.residente_id) : null,
        nombre: form.nombre,
        dpi: form.dpi || null,
        pasaporte: form.pasaporte || null,
        telefono: form.telefono,
        correo: form.correo,
        placa: form.placa || null,
        fecha_visita: form.fecha_visita.includes("-")
          ? form.fecha_visita.split("-").reverse().join("/")
          : form.fecha_visita
      }

      const data = await apiRequest(`${API_URLS.VECINO}/vecino/preregistro`, {
        method: "POST",
        body: JSON.stringify(payload)
      })

      mostrarOk(data, "Prerregistro realizado correctamente")
      setForm(formInicial)
    } catch (e) {
      setError(errorSimple(e))
      setForm(formInicial)
    }
  }


// FUNCIÓN/VARIABLE confirmarPreregistro: maneja estado, eventos, llamadas API o datos de la pantalla.
  const confirmarPreregistro = async (e) => {
    e.preventDefault()
    setError("")
    setResultado(null)

    try {
      const data = await apiRequest(`${API_URLS.VECINO}/vecino/preregistro/confirmar`, {
        method: "PUT",
        body: JSON.stringify({
          preregistro_id: Number(confirmacion.preregistro_id),
          correo_residente: confirmacion.correo_residente,
          codigo_confirmacion: confirmacion.codigo_confirmacion,
          confirmar: confirmacion.confirmar === true || confirmacion.confirmar === "true"
        })
      })

      mostrarOk(data, "Confirmación enviada correctamente")
      setConfirmacion(confirmacionInicial)
    } catch (e) {
      setError(errorSimple(e))
      setConfirmacion(confirmacionInicial)
    }
  }


// FUNCIÓN/VARIABLE cargarSolicitudes: maneja estado, eventos, llamadas API o datos de la pantalla.
  const cargarSolicitudes = async () => {
    setError("")
    setResultado(null)

    try {
      const data = await apiRequest(`${API_URLS.VECINO}/vecino/visitas/manual/solicitudes`)
      setSolicitudes(data)
    } catch (e) {
      setError(errorSimple(e))
    }
  }


// FUNCIÓN/VARIABLE abrirRespuestaSolicitud: maneja estado, eventos, llamadas API o datos de la pantalla.
  const abrirRespuestaSolicitud = (solicitud, autorizar) => {
    setSolicitudActiva({ ...solicitud, autorizar })
    setRespuestaManual({ nombre_residente: "", correo_residente: "" })
    setError("")
    setResultado(null)
  }


// FUNCIÓN/VARIABLE responderSolicitud: maneja estado, eventos, llamadas API o datos de la pantalla.
  const responderSolicitud = async (e) => {
    e.preventDefault()

    if (!solicitudActiva) return

    setError("")
    setResultado(null)

    try {
      const data = await apiRequest(`${API_URLS.VECINO}/vecino/visitas/manual/confirmar`, {
        method: "PUT",
        body: JSON.stringify({
          solicitud_id: solicitudActiva.solicitud_id,
          nombre_residente: respuestaManual.nombre_residente,
          correo_residente: respuestaManual.correo_residente,
          codigo_autorizacion: solicitudActiva.codigo_autorizacion,
          autorizar: solicitudActiva.autorizar
        })
      })

      mostrarOk(
        data,
        solicitudActiva.autorizar
          ? "Visita autorizada correctamente"
          : "Visita rechazada correctamente"
      )

      setSolicitudActiva(null)
      setRespuestaManual({ nombre_residente: "", correo_residente: "" })
      cargarSolicitudes()
    } catch (e) {
      setError(errorSimple(e))
      setRespuestaManual({ nombre_residente: "", correo_residente: "" })
    }
  }

// RENDER: estructura visual que se muestra al usuario.
  return (
    <div className="min-h-screen bg-slate-100">
      <Navbar />
      <main className="mx-auto max-w-7xl space-y-8 p-5 md:p-8">
        <section className="rounded-[2rem] bg-gradient-to-r from-sky-950 to-blue-700 p-8 text-white shadow-2xl shadow-green-950/20">
          <p className="text-sm font-bold uppercase tracking-[0.3em] text-blue-100">Vecino</p>
          <h1 className="mt-3 text-4xl font-black">Panel de Vecino</h1>
          <p className="mt-3 max-w-3xl text-blue-100">Genera prerregistros, confirma códigos y consulta el estado del sistema.</p>
        </section>

        <div className="grid gap-6 lg:grid-cols-2">
          <section className="card">
            <h2 className="mb-5 flex items-center gap-3 text-2xl font-black"><FaQrcode /> Crear prerregistro</h2>
            <form onSubmit={crearPreregistro} className="grid gap-4 md:grid-cols-2">
              <input name="vivienda_id" value={form.vivienda_id} onChange={change} className="input" placeholder="ID vivienda" />
              <input name="residente_id" value={form.residente_id} onChange={change} className="input" placeholder="ID residente" />
              <input name="fecha_visita" value={form.fecha_visita} onChange={change} className="input" placeholder="dd/mm/yyyy" />
              <input name="nombre" value={form.nombre} onChange={change} className="input md:col-span-2" placeholder="Nombre visitante" />
              <input name="dpi" value={form.dpi} onChange={change} className="input" placeholder="DPI" />
              <input name="pasaporte" value={form.pasaporte} onChange={change} className="input" placeholder="Pasaporte" />
              <input name="telefono" value={form.telefono} onChange={change} className="input" placeholder="Teléfono" />
              <input name="correo" value={form.correo} onChange={change} className="input" placeholder="Correo residente" />
              <input name="placa" value={form.placa} onChange={change} className="input md:col-span-2" placeholder="Placa opcional" />
              <button className="btn-primary md:col-span-2">Generar QR y enviar correo</button>
            </form>
          </section>

          <section className="card transition duration-300 hover:-translate-y-1 hover:shadow-2xl">
            <h2 className="mb-5 flex items-center gap-3 text-2xl font-black"><FaCheckCircle /> Confirmar prerregistro</h2>
            <form onSubmit={confirmarPreregistro} className="space-y-4">
              <input name="preregistro_id" value={confirmacion.preregistro_id} onChange={changeConf} className="input" placeholder="ID preregistro" />
              <input name="correo_residente" value={confirmacion.correo_residente} onChange={changeConf} className="input" placeholder="Correo residente" />
              <input name="codigo_confirmacion" value={confirmacion.codigo_confirmacion} onChange={changeConf} className="input" placeholder="CONF-XXXXXXXX" />
              <select name="confirmar" value={confirmacion.confirmar} onChange={changeConf} className="input">
                <option value="true">Confirmar</option>
                <option value="false">Cancelar</option>
              </select>
              <button className="btn-primary w-full">Enviar confirmación</button>
            </form>
          </section>
        </div>

        {error && <div className="result-error font-bold">{error}</div>}
        {resultado && <div className="result-ok font-bold">{resultado}</div>}

        <section className="card">
          <h2 className="mb-5 text-2xl font-black">Solicitudes manuales pendientes</h2>

          <button onClick={cargarSolicitudes} className="btn-primary mb-5">Cargar solicitudes</button>

          {solicitudes.length > 0 && (
            <div className="overflow-x-auto">
              <table className="w-full text-left">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>Visitante</th>
                    <th>Residente</th>
                    <th>Estado</th>
                    <th>Fecha</th>
                    <th>Acción</th>
                  </tr>
                </thead>

                <tbody>
                  {solicitudes.map((s) => (
                    <tr key={s.solicitud_id} className="border-b last:border-0">
                      <td>{s.solicitud_id}</td>
                      <td>{s.visitante?.nombre}</td>
                      <td>{s.residente?.nombre || "-"}</td>
                      <td>{s.estado}</td>
                      <td>{s.fecha_solicitud ? new Date(s.fecha_solicitud).toLocaleString() : "-"}</td>
                      <td>
                        {s.estado === "PENDIENTE" && (
                          <div className="flex gap-2">
                            <button onClick={() => abrirRespuestaSolicitud(s, true)} className="rounded-lg bg-green-100 px-3 py-1 text-green-700">Aprobar</button>
                            <button onClick={() => abrirRespuestaSolicitud(s, false)} className="rounded-lg bg-red-100 px-3 py-1 text-red-700">Rechazar</button>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {solicitudActiva && (
            <form onSubmit={responderSolicitud} className="mt-6 rounded-3xl border border-slate-200 bg-slate-50 p-5">
              <h3 className="mb-4 text-xl font-black">
                {solicitudActiva.autorizar ? "Aprobar solicitud" : "Rechazar solicitud"}
              </h3>
              <p className="mb-4 text-sm text-slate-500">
                Ingresa nombre y correo del residente vigente para validar la autorización.
              </p>
              <div className="grid gap-4 md:grid-cols-2">
                <input className="input" placeholder="Nombre del residente" value={respuestaManual.nombre_residente} onChange={(e) => setRespuestaManual({ ...respuestaManual, nombre_residente: e.target.value })} />
                <input className="input" placeholder="Correo del residente" value={respuestaManual.correo_residente} onChange={(e) => setRespuestaManual({ ...respuestaManual, correo_residente: e.target.value })} />
                <button className="btn-primary md:col-span-2">Enviar respuesta</button>
              </div>
            </form>
          )}
        </section>

        <StatusPanel />
      </main>
    </div>
  )
}

export default VecinoDashboard
