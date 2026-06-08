/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/pages/AdminDashboard.jsx
 *
 * Descripción:
 * Panel administrativo para viviendas, residentes, proveedores y reportes.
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
import StatusPanel from "../components/StatusPanel"
import { API_URLS, apiRequest, mensajeSimple, errorSimple } from "../config/api"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import {
  FaHome,
  FaTrash,
  FaPlusCircle,
  FaSyncAlt,
  FaUsers,
  FaBuilding,
  FaClipboardList,
  FaEdit,
  FaHistory
} from "react-icons/fa"


// COMPONENTE/FUNCIÓN formatearFechaGuatemala: controla una parte visual o lógica de la interfaz.
function formatearFechaGuatemala(valor) {
  if (!valor) return "-"

  const texto = String(valor)
  const limpio = texto.replace("T", " ").replace(/\.\d+$/, "").replace(/Z$/, "")
  const partes = limpio.match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?/)

  if (partes) {
    const [, anio, mes, dia, hora, minuto, segundo = "00"] = partes
    return `${dia}/${mes}/${anio} ${hora}:${minuto}:${segundo}`
  }

  return new Date(valor).toLocaleString("es-GT", {
    timeZone: "America/Guatemala",
    hour12: false
  })
}


// COMPONENTE/FUNCIÓN AdminDashboard: controla una parte visual o lógica de la interfaz.
function AdminDashboard() {
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [direccion, setDireccion] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [descripcion, setDescripcion] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [viviendas, setViviendas] = useState([])
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [residentes, setResidentes] = useState([])
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [proveedores, setProveedores] = useState([])
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [historialProveedor, setHistorialProveedor] = useState([])
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [proveedorConsultaId, setProveedorConsultaId] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [proveedorPlaca, setProveedorPlaca] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [nuevaPlaca, setNuevaPlaca] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [editVivienda, setEditVivienda] = useState(null)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [editResidente, setEditResidente] = useState(null)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [historialVisitas, setHistorialVisitas] = useState([])
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [viviendaHistorial, setViviendaHistorial] = useState("")

// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [proveedor, setProveedor] = useState({
  nombre: "",
  empresa: "",
  tipo_servicio: "",
  placa_actual: ""
})
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [mensaje, setMensaje] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [error, setError] = useState("")
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [cargando, setCargando] = useState(false)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [residente, setResidente] = useState({
  vivienda_id: "",
  nombre: "",
  correo: "",
  telefono: "",
  tipo_residente: "PROPIETARIO"
})


// FUNCIÓN/VARIABLE cargarViviendas: maneja estado, eventos, llamadas API o datos de la pantalla.
  const cargarViviendas = async () => {
    try {
      setCargando(true)
      const data = await apiRequest(`${API_URLS.ADMIN}/administracion/viviendas`)
      setViviendas(data)
    } catch (e) {
      setError(errorSimple(e))
    } finally {
      setCargando(false)
    }
  }


// FUNCIÓN/VARIABLE cargarResidentes: maneja estado, eventos, llamadas API o datos de la pantalla.
  const cargarResidentes = async () => {
  try {
    const data = await apiRequest(`${API_URLS.ADMIN}/administracion/residentes`)
    setResidentes(data)
  } catch (e) {
    setError(errorSimple(e))
  }
}


// FUNCIÓN/VARIABLE cargarProveedores: maneja estado, eventos, llamadas API o datos de la pantalla.
  const cargarProveedores = async () => {
  try {
    const data = await apiRequest(
      `${API_URLS.ADMIN}/administracion/proveedores`
    )

    setProveedores(data)
  } catch (e) {
    setError(errorSimple(e))
  }
}


// FUNCIÓN/VARIABLE cargarHistorialProveedor: maneja estado, eventos, llamadas API o datos de la pantalla.
const cargarHistorialProveedor = async () => {
  try {
    const data = await apiRequest(
      `${API_URLS.ADMIN}/administracion/proveedores/${proveedorConsultaId}`
    )

    setHistorialProveedor(data.historial_placas || [])
  } catch (e) {
    setError(errorSimple(e))
  }
}


// FUNCIÓN/VARIABLE crearProveedor: maneja estado, eventos, llamadas API o datos de la pantalla.
const crearProveedor = async (e) => {
  e.preventDefault()

  setMensaje("")
  setError("")

  try {
    const data = await apiRequest(
      `${API_URLS.ADMIN}/administracion/proveedores`,
      {
        method: "POST",
        body: JSON.stringify(proveedor)
      }
    )

    setMensaje(data.mensaje)

    setProveedor({
      nombre: "",
      empresa: "",
      tipo_servicio: "",
      placa_actual: ""
    })

    cargarProveedores()
  } catch (e) {
    setError(errorSimple(e))
  }
}


// FUNCIÓN/VARIABLE desactivarProveedor: maneja estado, eventos, llamadas API o datos de la pantalla.
  const desactivarProveedor = async (id) => {
  if (!confirm("¿Deseas desactivar este proveedor?")) return

  try {
    const data = await apiRequest(
      `${API_URLS.ADMIN}/administracion/proveedores/${id}/desactivar`,
      {
        method: "PUT"
      }
    )

    setMensaje(data.mensaje)
    cargarProveedores()

  } catch (e) {
    setError(errorSimple(e))
  }
}


// FUNCIÓN/VARIABLE actualizarPlacaProveedor: maneja estado, eventos, llamadas API o datos de la pantalla.
const actualizarPlacaProveedor = async (e) => {
  e.preventDefault()

  setMensaje("")
  setError("")

  try {
    const data = await apiRequest(
      `${API_URLS.ADMIN}/administracion/proveedores/actualizar-placa`,
      {
        method: "PUT",
        body: JSON.stringify({
          proveedor_id: Number(proveedorPlaca),
          nueva_placa: nuevaPlaca
        })
      }
    )

    setMensaje(data.mensaje)

    setProveedorPlaca("")
    setNuevaPlaca("")

    cargarProveedores()

  } catch (e) {
    setError(errorSimple(e))
  }
}


// FUNCIÓN/VARIABLE crearVivienda: maneja estado, eventos, llamadas API o datos de la pantalla.
  const crearVivienda = async (e) => {
    e.preventDefault()
    setMensaje("")
    setError("")

    try {
      const data = await apiRequest(`${API_URLS.ADMIN}/administracion/viviendas`, {
        method: "POST",
        body: JSON.stringify({ direccion, descripcion: descripcion || null })
      })

      setMensaje(`Vivienda registrada. Número de casa: ${data.numero_casa}`)
      setDireccion("")
      setDescripcion("")
      cargarViviendas()
    } catch (e) {
      setError(errorSimple(e))
    }
  }


// FUNCIÓN/VARIABLE crearResidente: maneja estado, eventos, llamadas API o datos de la pantalla.
const crearResidente = async (e) => {
  e.preventDefault()

  setMensaje("")
  setError("")

  try {
    const data = await apiRequest(`${API_URLS.ADMIN}/administracion/residentes`, {
      method: "POST",
      body: JSON.stringify({
        vivienda_id: Number(residente.vivienda_id),
        nombre: residente.nombre,
        correo: residente.correo,
        telefono: residente.telefono,
        tipo_residente: residente.tipo_residente
      })
    })

    setMensaje(data.mensaje)

    setResidente({
      vivienda_id: "",
      nombre: "",
      correo: "",
      telefono: "",
      tipo_residente: "PROPIETARIO"
    })

  } catch (e) {
    setError(errorSimple(e))
  }
}


// FUNCIÓN/VARIABLE registrarResidente: maneja estado, eventos, llamadas API o datos de la pantalla.
const registrarResidente = async (e) => {
  e.preventDefault()

  setMensaje("")
  setError("")

  try {
    const data = await apiRequest(`${API_URLS.ADMIN}/administracion/residentes`, {
      method: "POST",
      body: JSON.stringify(residente)
    })

    setMensaje(data.mensaje || "Residente registrado correctamente")

    setResidente({
      vivienda_id: "",
      nombre: "",
      correo: "",
      telefono: "",
      tipo_residente: "PROPIETARIO"
    })

  } catch (e) {
    setError(errorSimple(e))
  }
}


// FUNCIÓN/VARIABLE eliminarVivienda: maneja estado, eventos, llamadas API o datos de la pantalla.
  const eliminarVivienda = async (id) => {
    setMensaje("")
    setError("")

    if (!confirm("¿Seguro que deseas eliminar esta vivienda? Solo se eliminará si no tiene historial.")) return

    try {
      const data = await apiRequest(`${API_URLS.ADMIN}/administracion/viviendas/${id}`, {
        method: "DELETE"
      })
      setMensaje(data.mensaje)
      cargarViviendas()
    } catch (e) {
      setError(errorSimple(e))
    }
  }



// FUNCIÓN/VARIABLE abrirEditarVivienda: maneja estado, eventos, llamadas API o datos de la pantalla.
  const abrirEditarVivienda = (vivienda) => {
    setEditVivienda({
      id: vivienda.id,
      direccion: vivienda.direccion || "",
      descripcion: vivienda.descripcion || "",
      estado: vivienda.estado || "OCUPADA"
    })
    setMensaje("")
    setError("")
  }


// FUNCIÓN/VARIABLE actualizarVivienda: maneja estado, eventos, llamadas API o datos de la pantalla.
  const actualizarVivienda = async (e) => {
    e.preventDefault()
    setMensaje("")
    setError("")

    try {
      const data = await apiRequest(`${API_URLS.ADMIN}/administracion/viviendas/${editVivienda.id}`, {
        method: "PUT",
        body: JSON.stringify({
          direccion: editVivienda.direccion,
          descripcion: editVivienda.descripcion || null,
          estado: editVivienda.estado
        })
      })

      setMensaje(mensajeSimple(data, "Vivienda actualizada correctamente"))
      setEditVivienda(null)
      cargarViviendas()
      cargarResidentes()
    } catch (e) {
      setError(errorSimple(e))
    }
  }


// FUNCIÓN/VARIABLE abrirEditarResidente: maneja estado, eventos, llamadas API o datos de la pantalla.
  const abrirEditarResidente = (residente) => {
    setEditResidente({
      id: residente.id,
      nombre: residente.nombre || "",
      correo: residente.correo || "",
      telefono: residente.telefono || "",
      tipo_residente: residente.tipo_residente || "PROPIETARIO"
    })
    setMensaje("")
    setError("")
  }


// FUNCIÓN/VARIABLE actualizarResidente: maneja estado, eventos, llamadas API o datos de la pantalla.
  const actualizarResidente = async (e) => {
    e.preventDefault()
    setMensaje("")
    setError("")

    try {
      const data = await apiRequest(`${API_URLS.ADMIN}/administracion/residentes/${editResidente.id}/actualizar`, {
        method: "PUT",
        body: JSON.stringify({
          nombre: editResidente.nombre,
          correo: editResidente.correo,
          telefono: editResidente.telefono,
          tipo_residente: editResidente.tipo_residente
        })
      })

      setMensaje(mensajeSimple(data, "Residente actualizado correctamente"))
      setEditResidente(null)
      cargarResidentes()
    } catch (e) {
      setError(errorSimple(e))
    }
  }


// FUNCIÓN/VARIABLE desactivarResidente: maneja estado, eventos, llamadas API o datos de la pantalla.
  const desactivarResidente = async (id) => {
    if (!confirm("¿Deseas desactivar este residente? Quedará en historial como ex-residente.")) return

    setMensaje("")
    setError("")

    try {
      const data = await apiRequest(`${API_URLS.ADMIN}/administracion/residentes/${id}/desactivar`, {
        method: "PUT"
      })

      setMensaje(mensajeSimple(data, "Residente desactivado correctamente"))
      cargarResidentes()
      cargarViviendas()
    } catch (e) {
      setError(errorSimple(e))
    }
  }


// FUNCIÓN/VARIABLE cargarHistorialVisitas: maneja estado, eventos, llamadas API o datos de la pantalla.
  const cargarHistorialVisitas = async () => {
    setMensaje("")
    setError("")

    try {
      const query = viviendaHistorial ? `?vivienda_id=${viviendaHistorial}` : ""
      const data = await apiRequest(`${API_URLS.ADMIN}/administracion/reportes/historial-visitas${query}`)
      setHistorialVisitas(data)
    } catch (e) {
      setError(errorSimple(e))
    }
  }

// EFECTO: ejecuta lógica automática al cargar o actualizar el componente.
  useEffect(() => {
    cargarViviendas()
    cargarResidentes()
    cargarProveedores()
  }, [])

  const residentesActuales = residentes.filter(
    (r) => r.vigente && r.nombre !== "****" && r.tipo_residente !== "DESOCUPADA"
  )

// RENDER: estructura visual que se muestra al usuario.
  return (
    <div className="min-h-screen bg-slate-100">
      <Navbar />

      <main className="mx-auto max-w-7xl space-y-8 p-5 md:p-8">
        <section className="rounded-[2rem] bg-gradient-to-r from-emerald-950 to-emerald-700 p-8 text-white shadow-2xl shadow-blue-950/20">
          <p className="text-sm font-bold uppercase tracking-[0.3em] text-emerald-100">Administración</p>
          <h1 className="mt-3 text-4xl font-black">Panel de Administración</h1>
          <p className="mt-3 max-w-3xl text-emerald-50">Gestiona viviendas, residentes, proveedores y reportes del sistema.</p>
        </section>

        <section className="grid gap-5 md:grid-cols-3">
  <div className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-bold text-slate-500">Viviendas</p>
        <h3 className="mt-2 text-4xl font-black text-emerald-700">
          {viviendas.length}
        </h3>
      </div>

      <div className="grid h-16 w-16 place-items-center rounded-3xl bg-emerald-100 text-2xl text-emerald-700">
        <FaBuilding />
      </div>
    </div>
  </div>

  <div className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-bold text-slate-500">Sistema</p>
        <h3 className="mt-2 text-2xl font-black text-green-700">
          Activo
        </h3>
      </div>

      <div className="grid h-16 w-16 place-items-center rounded-3xl bg-green-100 text-2xl text-green-700">
        <FaClipboardList />
      </div>
    </div>
  </div>

  <div className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
    <div className="flex items-center justify-between">
      <div>
        <p className="text-sm font-bold text-slate-500">Administración</p>
        <h3 className="mt-2 text-2xl font-black text-emerald-700">
          Online
        </h3>
      </div>

      <div className="grid h-16 w-16 place-items-center rounded-3xl bg-emerald-100 text-2xl text-emerald-700">
        <FaUsers />
      </div>
    </div>
  </div>
</section>
        <div className="grid gap-6 lg:grid-cols-[420px_1fr]">
          <section className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
            <div className="mb-5 flex items-center gap-3">
              <div className="grid h-12 w-12 place-items-center rounded-2xl bg-emerald-700 text-white">
                <FaHome />
              </div>
              <div>
                <h2 className="text-2xl font-black">Registrar vivienda</h2>
                <p className="text-sm text-slate-500">El número de casa lo genera el backend.</p>
              </div>
            </div>

            <form onSubmit={crearVivienda} className="space-y-4">
              <input value={direccion} onChange={(e) => setDireccion(e.target.value)} className="input" placeholder="Dirección o sector" />
              <textarea value={descripcion} onChange={(e) => setDescripcion(e.target.value)} className="input min-h-28" placeholder="Descripción opcional" />
              <button className="btn-primary w-full"><FaPlusCircle />Guardar vivienda</button>
            </form>

            {mensaje && <p className="mt-4 rounded-2xl bg-green-50 p-3 font-bold text-green-700">{mensaje}</p>}
            {error && <p className="mt-4 rounded-2xl bg-red-50 p-3 font-bold text-red-700">{error}</p>}
          </section>

          <section className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
                <h2 className="mb-5 text-2xl font-black">Registrar residente</h2>

            <form onSubmit={registrarResidente} className="space-y-4">

    <select
      className="input"
      value={residente.vivienda_id}
      onChange={(e) =>
        setResidente({ ...residente, vivienda_id: e.target.value })
      }
    >
      <option value="">Seleccione vivienda</option>

      {viviendas.map((v) => (
        <option key={v.id} value={v.id}>
          Casa #{v.numero_casa} - {v.direccion}
        </option>
      ))}
    </select>

    <input
      className="input"
      placeholder="Nombre residente"
      value={residente.nombre}
      onChange={(e) =>
        setResidente({ ...residente, nombre: e.target.value })
      }
    />

    <input
      className="input"
      placeholder="Correo"
      value={residente.correo}
      onChange={(e) =>
        setResidente({ ...residente, correo: e.target.value })
      }
    />

    <input
      className="input"
      placeholder="Teléfono"
      value={residente.telefono}
      onChange={(e) =>
        setResidente({ ...residente, telefono: e.target.value })
      }
    />

    <select
      className="input"
      value={residente.tipo_residente}
      onChange={(e) =>
        setResidente({
          ...residente,
          tipo_residente: e.target.value
        })
      }
    >
      <option value="PROPIETARIO">PROPIETARIO</option>
      <option value="ARRENDATARIO">ARRENDATARIO</option>
    </select>

    <button className="btn-primary w-full">
      Registrar residente
    </button>
  </form>
</section>

<section className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
  <h2 className="mb-5 text-2xl font-black">
    Registrar proveedor frecuente
  </h2>

  <form onSubmit={crearProveedor} className="space-y-4">

    <input
      className="input"
      placeholder="Nombre proveedor"
      value={proveedor.nombre}
      onChange={(e) =>
        setProveedor({
          ...proveedor,
          nombre: e.target.value
        })
      }
    />

    <input
      className="input"
      placeholder="Empresa"
      value={proveedor.empresa}
      onChange={(e) =>
        setProveedor({
          ...proveedor,
          empresa: e.target.value
        })
      }
    />

    <input
      className="input"
      placeholder="Tipo de servicio"
      value={proveedor.tipo_servicio}
      onChange={(e) =>
        setProveedor({
          ...proveedor,
          tipo_servicio: e.target.value
        })
      }
    />

    <input
      className="input"
      placeholder="Placa"
      value={proveedor.placa_actual}
      onChange={(e) =>
        setProveedor({
          ...proveedor,
          placa_actual: e.target.value
        })
      }
    />

    <button className="btn-primary w-full">
      Registrar proveedor
    </button>

  </form>

  <hr className="my-6" />

<h3 className="mb-4 text-xl font-black">
  Actualizar placa
</h3>

<form
  onSubmit={actualizarPlacaProveedor}
  className="space-y-4"
>
  <input
    className="input"
    placeholder="ID proveedor"
    value={proveedorPlaca}
    onChange={(e) =>
      setProveedorPlaca(e.target.value)
    }
  />

  <input
    className="input"
    placeholder="Nueva placa"
    value={nuevaPlaca}
    onChange={(e) =>
      setNuevaPlaca(e.target.value)
    }
  />

  <button className="btn-primary w-full">
    Actualizar placa
  </button>
</form>

  <hr className="my-6" />
<h3 className="mb-4 text-xl font-black">
  Proveedores registrados
</h3>

<button
  onClick={cargarProveedores}
  className="btn-secondary mb-4"
>
  Actualizar
</button>

<div className="max-h-72 overflow-y-auto">
  <table className="w-full min-w-[850px] text-left text-sm">
    <thead>
      <tr className="border-b text-slate-500">
      <th className="py-3 px-3">ID</th>
      <th className="py-3 px-3">Nombre</th>
      <th className="py-3 px-3">Empresa</th>
      <th className="py-3 px-3">Placa</th>
      <th className="py-3 px-3">Estado</th>
      <th className="py-3 px-3">Acción</th>
    </tr>
  </thead>

    <tbody>
      {proveedores.map((p) => (
        <tr
          key={p.id}
          className="border-b last:border-0 hover:bg-slate-50"
        >
        <td className="px-3 py-3">{p.id}</td>

        <td className="px-3 py-3 font-semibold">
          {p.nombre}
        </td>

        <td className="px-3 py-3">
          {p.empresa}
        </td>

        <td className="px-3 py-3">
          {p.placa_actual}
        </td>

        <td className="px-3 py-3 whitespace-nowrap">
          <span
            className={
              p.activo
                ? "rounded-full bg-green-100 px-3 py-1 text-xs font-bold text-green-700"
                : "rounded-full bg-red-100 px-3 py-1 text-xs font-bold text-red-700"
          }
        >
          {p.activo ? "ACTIVO" : "INACTIVO"}
        </span>
      </td>

      <td>
        {p.activo && (
          <button
            onClick={() => desactivarProveedor(p.id)}
            className="rounded-xl bg-red-50 px-3 py-2 text-red-700 transition hover:bg-red-100"
          >
            Desactivar
          </button>
        )}
      </td>
    </tr>
  ))}
</tbody>
  </table>
</div>
<hr className="my-6" />

<h3 className="mb-4 text-xl font-black">
  Historial de placas
</h3>

<div className="flex gap-3 mb-4">
  <input
    className="input"
    placeholder="ID proveedor"
    value={proveedorConsultaId}
    onChange={(e) => setProveedorConsultaId(e.target.value)}
  />

  <button
    onClick={cargarHistorialProveedor}
    className="btn-primary"
  >
    Consultar
  </button>
</div>

{historialProveedor.length > 0 && (
  <div className="overflow-x-auto">
    <table className="w-full text-left text-sm">
      <thead>
        <tr>
          <th>Placa</th>
          <th>Fecha inicio</th>
          <th>Fecha fin</th>
          <th>Vigente</th>
        </tr>
      </thead>

      <tbody>
        {historialProveedor.map((h) => (
          <tr key={h.id}>
            <td>{h.placa}</td>
            <td>{h.fecha_inicio}</td>
            <td>{h.fecha_fin || "-"}</td>
            <td>{h.vigente ? "Sí" : "No"}</td>
          </tr>
        ))}
      </tbody>
    </table>
  </div>
)}
</section>  

          <section className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
            <div className="mb-5 flex items-center justify-between">
              <h2 className="text-2xl font-black">Viviendas registradas</h2>
              <button onClick={cargarViviendas} className="btn-secondary"><FaSyncAlt /> Actualizar</button>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full min-w-[720px] text-left">
                <thead>
                  <tr className="border-b text-sm text-slate-500">
                    <th className="pr-6">ID</th>
                    <th className="py-3">Casa</th>
                    <th>Dirección</th>
                    <th>Descripción</th>
                    <th>Estado</th>
                    <th>Acción</th>
                  </tr>
                </thead>
                <tbody>
                  {viviendas.map((v) => (
                    <tr key={v.id} className="border-b transition hover:bg-slate-50 last:border-0">
                      <td className="pr-6">{v.id}</td>
                      <td className="py-4 font-black text-emerald-700">#{v.numero_casa}</td>
                      <td>{v.direccion}</td>
                      <td className="text-slate-500">{v.descripcion || "-"}</td>
                      <td><span className="rounded-full bg-green-100 px-3 py-1 text-xs font-bold text-green-700">{v.estado}</span></td>
                      <td>
                        <div className="flex gap-2">
                          <button onClick={() => abrirEditarVivienda(v)} className="rounded-xl bg-blue-50 px-3 py-2 text-blue-700 transition hover:scale-105 hover:bg-blue-100" title="Editar vivienda">
                            <FaEdit />
                          </button>
                          <button onClick={() => eliminarVivienda(v.id)} className="rounded-xl bg-red-50 px-3 py-2 text-red-700 transition hover:scale-105 hover:bg-red-100" title="Eliminar vivienda">
                            <FaTrash />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                  {!viviendas.length && (
                    <tr><td colSpan="5" className="py-8 text-center text-slate-500">{cargando ? "Cargando..." : "No hay viviendas registradas"}</td></tr>
                  )}
                </tbody>
              </table>
            </div>
          </section>

          {editVivienda && (
            <section className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70 lg:col-span-2">
              <h2 className="mb-5 text-2xl font-black">Modificar vivienda</h2>
              <form onSubmit={actualizarVivienda} className="grid gap-4 md:grid-cols-3">
                <input className="input" value={editVivienda.direccion} onChange={(e) => setEditVivienda({ ...editVivienda, direccion: e.target.value })} placeholder="Dirección" />
                <input className="input" value={editVivienda.descripcion} onChange={(e) => setEditVivienda({ ...editVivienda, descripcion: e.target.value })} placeholder="Descripción" />
                <select className="input" value={editVivienda.estado} onChange={(e) => setEditVivienda({ ...editVivienda, estado: e.target.value })}>
                  <option value="OCUPADA">OCUPADA</option>
                  <option value="DESOCUPADA">DESOCUPADA</option>
                </select>
                <button className="btn-primary md:col-span-2">Guardar cambios</button>
                <button type="button" onClick={() => setEditVivienda(null)} className="btn-secondary">Cancelar</button>
              </form>
            </section>
          )}

          <section className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70 lg:col-span-2">
  <div className="mb-5 flex items-center justify-between">
    <h2 className="text-2xl font-black">
      Residentes registrados
    </h2>

    <button
      onClick={cargarResidentes}
      className="btn-secondary"
    >
      Actualizar
    </button>
  </div>

  <div className="overflow-x-auto">
    <table className="w-full min-w-[1100px] text-left">
      <thead>
        <tr className="border-b text-sm text-slate-500">
          <th className="py-3">ID</th>
          <th>Vivienda</th>
          <th>Nombre</th>
          <th>Correo</th>
          <th>Teléfono</th>
          <th>Tipo</th>
          <th>Estado</th>
          <th>Acción</th>
        </tr>
      </thead>

      <tbody>
        {residentesActuales.map((r) => (
          <tr key={r.id} className="border-b last:border-0">
            <td className="py-4 font-black text-emerald-700">
              #{r.id}
            </td>

            <td>{r.vivienda_id}</td>
            <td>{r.nombre}</td>
            <td>{r.correo}</td>
            <td>{r.telefono}</td>

            <td>
              <span className="rounded-full bg-emerald-100 px-3 py-1 text-xs font-bold text-emerald-700">
                {r.tipo_residente}
              </span>
            </td>
            <td>
              <span className={r.vigente ? "rounded-full bg-green-100 px-3 py-1 text-xs font-bold text-green-700" : "rounded-full bg-red-100 px-3 py-1 text-xs font-bold text-red-700"}>
                {r.vigente ? "VIGENTE" : "HISTÓRICO"}
              </span>
            </td>
            <td>
              {r.vigente && r.nombre !== "****" && (
                <div className="flex gap-2">
                  <button onClick={() => abrirEditarResidente(r)} className="rounded-xl bg-blue-50 px-3 py-2 text-blue-700 transition hover:bg-blue-100">
                    <FaEdit />
                  </button>
                  <button onClick={() => desactivarResidente(r.id)} className="rounded-xl bg-red-50 px-3 py-2 text-red-700 transition hover:bg-red-100">
                    <FaTrash />
                  </button>
                </div>
              )}
            </td>
          </tr>
        ))}

        {!residentesActuales.length && (
          <tr>
            <td
              colSpan="8"
              className="py-8 text-center text-slate-500"
            >
              No hay residentes registrados
            </td>
          </tr>
        )}
      </tbody>
    </table>
  </div>
</section>
        </div>

        {editResidente && (
          <section className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
            <h2 className="mb-5 text-2xl font-black">Modificar residente</h2>
            <form onSubmit={actualizarResidente} className="grid gap-4 md:grid-cols-2">
              <input className="input" placeholder="Nombre" value={editResidente.nombre} onChange={(e) => setEditResidente({ ...editResidente, nombre: e.target.value })} />
              <input className="input" placeholder="Correo" value={editResidente.correo} onChange={(e) => setEditResidente({ ...editResidente, correo: e.target.value })} />
              <input className="input" placeholder="Teléfono" value={editResidente.telefono} onChange={(e) => setEditResidente({ ...editResidente, telefono: e.target.value })} />
              <select className="input" value={editResidente.tipo_residente} onChange={(e) => setEditResidente({ ...editResidente, tipo_residente: e.target.value })}>
                <option value="PROPIETARIO">PROPIETARIO</option>
                <option value="ARRENDATARIO">ARRENDATARIO</option>
              </select>
              <button className="btn-primary">Guardar residente</button>
              <button type="button" onClick={() => setEditResidente(null)} className="btn-secondary">Cancelar</button>
            </form>
          </section>
        )}

        <section className="rounded-3xl bg-white p-6 shadow-xl shadow-slate-200/70">
          <div className="mb-5 flex items-center justify-between">
            <h2 className="flex items-center gap-3 text-2xl font-black"><FaHistory /> Historial de visitas</h2>
            <button onClick={cargarHistorialVisitas} className="btn-secondary"><FaSyncAlt /> Actualizar</button>
          </div>
          <div className="mb-5 flex gap-3">
            <input className="input" placeholder="ID vivienda opcional" value={viviendaHistorial} onChange={(e) => setViviendaHistorial(e.target.value)} />
            <button onClick={cargarHistorialVisitas} className="btn-primary">Consultar</button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[900px] text-left text-sm">
              <thead>
                <tr className="border-b text-slate-500">
                  <th className="py-3">ID</th>
                  <th>Visitante</th>
                  <th>Casa</th>
                  <th>Residente</th>
                  <th>Placa</th>
                  <th>Tipo</th>
                  <th>Estado</th>
                  <th>Ingreso</th>
                  <th>Salida</th>
                </tr>
              </thead>
              <tbody>
                {historialVisitas.map((h) => (
                  <tr key={h.id} className="border-b last:border-0">
                    <td className="py-3 font-black text-emerald-700">#{h.id}</td>
                    <td>{h.visitante?.nombre || "-"}</td>
                    <td>{h.vivienda?.numero_casa ? `#${h.vivienda.numero_casa}` : "-"}</td>
                    <td>{h.residente?.nombre || "-"}</td>
                    <td>{h.vehiculo?.placa || "-"}</td>
                    <td>{h.tipo_ingreso}</td>
                    <td>{h.estado}</td>
                    <td>{h.fecha_ingreso ? formatearFechaGuatemala(h.fecha_ingreso) : "-"}</td>
                    <td>{h.fecha_salida ? formatearFechaGuatemala(h.fecha_salida) : "-"}</td>
                  </tr>
                ))}
                {!historialVisitas.length && (
                  <tr><td colSpan="9" className="py-8 text-center text-slate-500">No hay historial cargado</td></tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        <StatusPanel />
      </main>
    </div>
  )
}

export default AdminDashboard
