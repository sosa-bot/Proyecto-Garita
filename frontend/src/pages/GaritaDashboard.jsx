/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/pages/GaritaDashboard.jsx
 *
 * Descripción:
 * Panel garita para validar QR, registrar visitas, salidas y buscar placas.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
import { useEffect, useState } from "react"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import Navbar from "../components/Navbar"
import QRScanner from "../components/QRScanner"
import StatusPanel from "../components/StatusPanel"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { API_URLS, apiRequest, mensajeSimple, errorSimple } from "../config/api"
import { FaCarSide, FaDoorOpen, FaQrcode, FaSearch } from "react-icons/fa"

const manualInicial = {
  numero_casa: "",
  residente_id: "",
  nombre: "",
  dpi: "",
  pasaporte: "",
  telefono: "",
  correo: "",
  tipo_vehiculo: "A_PIE",
  placa: ""
}


// COMPONENTE/FUNCIÓN GaritaDashboard: controla una parte visual o lógica de la interfaz.
function GaritaDashboard() {
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [qr, setQr] = useState({ qr_codigo: "", tipo_vehiculo: "A_PIE", placa: "" })
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [manual, setManual] = useState(manualInicial)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [residentesCasa, setResidentesCasa] = useState([])
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [mensajeResidente, setMensajeResidente] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [salidaId, setSalidaId] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [placaBuscar, setPlacaBuscar] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [resultado, setResultado] = useState(null)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [error, setError] = useState("")


// FUNCIÓN/VARIABLE cargarResidentesCasa: maneja estado, eventos, llamadas API o datos de la pantalla.
  const cargarResidentesCasa = async (numeroCasa) => {
    setMensajeResidente("")
    setResidentesCasa([])

    if (!numeroCasa || !/^\d+$/.test(String(numeroCasa))) {
      setManual((prev) => ({ ...prev, residente_id: "" }))
      return
    }

    try {
      const data = await apiRequest(`${API_URLS.AGENTE}/garita/viviendas/${numeroCasa}/residentes`)
      const residentes = data.residentes || []
      setResidentesCasa(residentes)

      if (residentes.length === 1) {
        setManual((prev) => ({ ...prev, residente_id: String(residentes[0].id) }))
        setMensajeResidente(`Residente seleccionado automáticamente: ${residentes[0].nombre}`)
      } else if (residentes.length > 1) {
        setManual((prev) => ({ ...prev, residente_id: "" }))
        setMensajeResidente("Seleccione el residente al que visita.")
      } else {
        setManual((prev) => ({ ...prev, residente_id: "" }))
        setMensajeResidente(data.mensaje || "Esta vivienda no tiene residentes activos.")
      }
    } catch (e) {
      setManual((prev) => ({ ...prev, residente_id: "" }))
      setMensajeResidente(errorSimple(e))
    }
  }

// EFECTO: ejecuta lógica automática al cargar o actualizar el componente.
  useEffect(() => {
    const numeroCasa = manual.numero_casa.trim()
    const timer = setTimeout(() => {
      cargarResidentesCasa(numeroCasa)
    }, 500)

// RENDER: estructura visual que se muestra al usuario.
    return () => clearTimeout(timer)
  }, [manual.numero_casa])


// FUNCIÓN/VARIABLE validarQR: maneja estado, eventos, llamadas API o datos de la pantalla.
  const validarQR = async (codigo = qr.qr_codigo) => {
    setError("")
    setResultado(null)
    try {
      const data = await apiRequest(`${API_URLS.AGENTE}/garita/qr/validar`, {
        method: "POST",
        body: JSON.stringify({
          qr_codigo: codigo,
          tipo_vehiculo: qr.tipo_vehiculo,
          placa: qr.tipo_vehiculo === "A_PIE" ? null : qr.placa
        })
      })
      setResultado(mensajeSimple(data, "Código QR validado correctamente"))
    } catch (e) {
      setError(errorSimple(e))
    }
  }


// FUNCIÓN/VARIABLE solicitarManual: maneja estado, eventos, llamadas API o datos de la pantalla.
  const solicitarManual = async (e) => {
    e.preventDefault()
    setError("")
    setResultado(null)

    if (!manual.numero_casa.trim() || !/^\d+$/.test(manual.numero_casa.trim())) {
      setError("El número de casa debe ser un número válido.")
      setManual(manualInicial)
      setResidentesCasa([])
      setMensajeResidente("")
      return
    }

    if (residentesCasa.length > 1 && !manual.residente_id) {
      setError("Seleccione el residente al que visita.")
      return
    }

    try {
      const data = await apiRequest(`${API_URLS.AGENTE}/garita/visitas/manual/solicitar`, {
        method: "POST",
        body: JSON.stringify({
          numero_casa: Number(manual.numero_casa),
          residente_id: manual.residente_id ? Number(manual.residente_id) : null,
          nombre: manual.nombre,
          dpi: manual.dpi || null,
          pasaporte: manual.pasaporte || null,
          telefono: manual.telefono,
          correo: manual.correo || null,
          tipo_vehiculo: manual.tipo_vehiculo,
          placa: manual.tipo_vehiculo === "A_PIE" ? null : manual.placa
        })
      })
      setResultado(mensajeSimple(data, "Solicitud de visita manual creada correctamente"))
      setManual(manualInicial)
      setResidentesCasa([])
      setMensajeResidente("")
    } catch (e) {
      setError(errorSimple(e))
      setManual(manualInicial)
      setResidentesCasa([])
      setMensajeResidente("")
    }
  }


// FUNCIÓN/VARIABLE registrarSalida: maneja estado, eventos, llamadas API o datos de la pantalla.
  const registrarSalida = async () => {
    setError("")
    setResultado(null)
    try {
      const data = await apiRequest(`${API_URLS.AGENTE}/garita/visitas/salida`, {
        method: "PUT",
        body: JSON.stringify({ visita_id: Number(salidaId) })
      })
      setResultado(mensajeSimple(data, "Salida registrada correctamente"))
      setSalidaId("")
    } catch (e) {
      setError(errorSimple(e))
      setSalidaId("")
    }
  }


// FUNCIÓN/VARIABLE buscarPlaca: maneja estado, eventos, llamadas API o datos de la pantalla.
  const buscarPlaca = async () => {
    setError("")
    setResultado(null)
    try {
      const data = await apiRequest(`${API_URLS.AGENTE}/garita/placas/buscar`, {
        method: "POST",
        body: JSON.stringify({ placa: placaBuscar })
      })

      if (data?.vivienda) {
        setResultado(
          `Casa: #${data.vivienda.numero_casa || "-"}\n` +
          `Dirección: ${data.vivienda.direccion || "-"}\n` +
          `Descripción: ${data.vivienda.descripcion || "-"}`
        )
      } else {
        setResultado(mensajeSimple(data, "Placa consultada correctamente"))
      }

      setPlacaBuscar("")
    } catch (e) {
      setError(errorSimple(e))
      setPlacaBuscar("")
    }
  }

// RENDER: estructura visual que se muestra al usuario.
  return (
    <div className="min-h-screen bg-slate-100">
      <Navbar />
      <main className="mx-auto max-w-7xl space-y-8 p-5 md:p-8">
        <section className="rounded-[2rem] bg-gradient-to-r from-orange-950 to-amber-700 p-8 text-white shadow-2xl shadow-orange-950/20">
          <p className="text-sm font-bold uppercase tracking-[0.3em] text-orange-100">Garita</p>
          <h1 className="mt-3 text-4xl font-black">Panel de Agente de Garita</h1>
          <p className="mt-3 max-w-3xl text-orange-100">Valida QR, registra visitas manuales, salidas y consulta placas.</p>
        </section>

        <div className="grid gap-6 lg:grid-cols-2">
          <section className="card">
            <h2 className="mb-5 flex items-center gap-3 text-2xl font-black"><FaQrcode /> Validar QR o código manual</h2>
            <QRScanner onDetected={(value) => { setQr({ ...qr, qr_codigo: value }); validarQR(value) }} />
            <div className="mt-5 grid gap-4 md:grid-cols-3">
              <input value={qr.qr_codigo} onChange={(e) => setQr({ ...qr, qr_codigo: e.target.value })} className="input md:col-span-3" placeholder="QR o código manual" />
              <select value={qr.tipo_vehiculo} onChange={(e) => setQr({ ...qr, tipo_vehiculo: e.target.value })} className="input">
                <option>A_PIE</option><option>CARRO</option><option>MOTO</option><option>CAMION</option><option>PANEL</option><option>OTRO</option>
              </select>
              <input value={qr.placa} onChange={(e) => setQr({ ...qr, placa: e.target.value })} className="input" placeholder="Placa" />
              <button onClick={() => validarQR()} className="btn-primary">Validar</button>
            </div>
          </section>

          <section className="card">
            <h2 className="mb-5 flex items-center gap-3 text-2xl font-black"><FaCarSide /> Visita manual</h2>
            <form onSubmit={solicitarManual} className="grid gap-4 md:grid-cols-2">
              <input className="input" placeholder="Número casa" value={manual.numero_casa} onChange={(e) => setManual({ ...manual, numero_casa: e.target.value })} />

              <select
                className="input"
                value={manual.residente_id}
                onChange={(e) => setManual({ ...manual, residente_id: e.target.value })}
                disabled={!manual.numero_casa || residentesCasa.length <= 1}
              >
                <option value="">
                  {residentesCasa.length > 1 ? "Seleccione residente" : "Residente automático"}
                </option>
                {residentesCasa.map((r) => (
                  <option key={r.id} value={r.id}>
                    #{r.id} - {r.nombre} ({r.tipo_residente})
                  </option>
                ))}
              </select>

              {mensajeResidente && (
                <p className="md:col-span-2 rounded-2xl bg-blue-50 px-4 py-3 text-sm font-bold text-blue-700">
                  {mensajeResidente}
                </p>
              )}

              <input className="input" placeholder="Nombre visitante" value={manual.nombre} onChange={(e) => setManual({ ...manual, nombre: e.target.value })} />
              <input className="input" placeholder="DPI" value={manual.dpi} onChange={(e) => setManual({ ...manual, dpi: e.target.value })} />
              <input className="input" placeholder="Pasaporte" value={manual.pasaporte} onChange={(e) => setManual({ ...manual, pasaporte: e.target.value })} />
              <input className="input" placeholder="Teléfono" value={manual.telefono} onChange={(e) => setManual({ ...manual, telefono: e.target.value })} />
              <input className="input" placeholder="Correo opcional" value={manual.correo} onChange={(e) => setManual({ ...manual, correo: e.target.value })} />
              <select className="input" value={manual.tipo_vehiculo} onChange={(e) => setManual({ ...manual, tipo_vehiculo: e.target.value })}>
                <option>A_PIE</option><option>CARRO</option><option>MOTO</option><option>CAMION</option><option>PANEL</option><option>OTRO</option>
              </select>
              <input className="input" placeholder="Placa" value={manual.placa} onChange={(e) => setManual({ ...manual, placa: e.target.value })} />
              <button className="btn-primary md:col-span-2">Solicitar autorización al residente</button>
            </form>
          </section>
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <section className="card">
            <h2 className="mb-5 flex items-center gap-3 text-2xl font-black"><FaDoorOpen /> Registrar salida</h2>
            <div className="flex gap-3">
              <input value={salidaId} onChange={(e) => setSalidaId(e.target.value)} className="input" placeholder="ID de visita" />
              <button onClick={registrarSalida} className="btn-primary">Registrar</button>
            </div>
          </section>

          <section className="card">
            <h2 className="mb-5 flex items-center gap-3 text-2xl font-black"><FaSearch /> Buscar placa</h2>
            <div className="flex gap-3">
              <input value={placaBuscar} onChange={(e) => setPlacaBuscar(e.target.value)} className="input" placeholder="Placa" />
              <button onClick={buscarPlaca} className="btn-primary">Buscar</button>
            </div>
          </section>
        </div>

        {error && <div className="result-error font-bold">{error}</div>}
        {resultado && <div className="result-ok whitespace-pre-line font-bold">{resultado}</div>}

        <StatusPanel />
      </main>
    </div>
  )
}

export default GaritaDashboard
