/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/config/api.js
 *
 * Descripción:
 * Configuración de URLs base y funciones fetch hacia los tres backends.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { obtenerTokenPorRol } from "../utils/auth"

export const API_URLS = {
  ADMIN: "http://localhost:8003",
  VECINO: "http://localhost:8002",
  AGENTE: "http://localhost:8001"
}

export const ROLE_PATHS = {
  ADMIN: "/admin",
  VECINO: "/vecino",
  AGENTE: "/garita"
}

export const LOGIN_ENDPOINTS = [
  { role: "ADMIN", url: `${API_URLS.ADMIN}/administracion/login` },
  { role: "VECINO", url: `${API_URLS.VECINO}/vecino/login` },
  { role: "AGENTE", url: `${API_URLS.AGENTE}/garita/login` }
]


// COMPONENTE/FUNCIÓN roleFromUrl: controla una parte visual o lógica de la interfaz.
function roleFromUrl(url) {
  if (url.includes(API_URLS.ADMIN) || url.includes("/administracion/")) return "ADMIN"
  if (url.includes(API_URLS.VECINO) || url.includes("/vecino/")) return "VECINO"
  if (url.includes(API_URLS.AGENTE) || url.includes("/garita/")) return "AGENTE"
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  return localStorage.getItem("garita_active_role")
}

const fieldNames = {
  vivienda_id: "ID de vivienda",
  residente_id: "ID de residente",
  preregistro_id: "ID de preregistro",
  solicitud_id: "ID de solicitud",
  visita_id: "ID de visita",
  proveedor_id: "ID de proveedor",
  numero_casa: "número de casa",
  correo: "correo",
  correo_residente: "correo del residente",
  password: "contraseña",
  dpi: "DPI",
  pasaporte: "pasaporte",
  telefono: "teléfono",
  placa: "placa",
  nombre: "nombre",
  nombre_residente: "nombre del residente",
  fecha_visita: "fecha de visita",
  codigo_confirmacion: "código de confirmación",
  codigo_autorizacion: "código de autorización"
}


// COMPONENTE/FUNCIÓN nombreCampo: controla una parte visual o lógica de la interfaz.
function nombreCampo(loc = []) {
  const key = [...loc].reverse().find((item) => typeof item === "string")
  return fieldNames[key] || key || "campo"
}


// COMPONENTE/FUNCIÓN traducirMensajeTecnico: controla una parte visual o lógica de la interfaz.
function traducirMensajeTecnico(msg = "", loc = []) {
  const texto = String(msg || "").trim()
  const campo = nombreCampo(loc)

  if (!texto) return "Ocurrió un error. Revise los datos ingresados."

  if (/Input should be a valid integer/i.test(texto)) return `El ${campo} debe ser un número válido.`
  if (/Input should be a valid number/i.test(texto)) return `El ${campo} debe ser un número válido.`
  if (/Input should be a valid string/i.test(texto)) return `El ${campo} debe ser texto válido.`
  if (/Input should be a valid boolean/i.test(texto)) return `El ${campo} debe tener una opción válida.`
  if (/Field required/i.test(texto)) return `El campo ${campo} es obligatorio.`
  if (/value is not a valid email address/i.test(texto)) return "El correo ingresado no es válido."
  if (/valid email/i.test(texto)) return "El correo ingresado no es válido."
  if (/JSON decode error/i.test(texto)) return "La información enviada no tiene un formato válido."
  if (/Failed to fetch/i.test(texto)) return "No se pudo conectar con el servidor. Revise que los backends estén activos."
  if (/NetworkError/i.test(texto)) return "No se pudo conectar con el servidor."
  if (/Unauthorized/i.test(texto)) return "No autorizado. Inicie sesión nuevamente."
  if (/Forbidden/i.test(texto)) return "No tiene permiso para realizar esta acción."
  if (/Not Found/i.test(texto)) return "No se encontró la información solicitada."
  if (/Internal Server Error/i.test(texto)) return "Ocurrió un error interno en el servidor."

  if (/psycopg2\.errors|sqlalchemy|SELECT|INSERT|UPDATE|DELETE|UndefinedColumn|Traceback|ProgrammingError|OperationalError|IntegrityError/i.test(texto)) {
    return "No se pudo completar la operación. Revise los datos ingresados."
  }

  return texto
}

export function mensajeSimple(data, fallback = "Operación realizada correctamente") {
  if (typeof data === "string") return traducirMensajeTecnico(data)
  if (data?.mensaje) return traducirMensajeTecnico(data.mensaje)
  return fallback
}

export function errorSimple(error) {
  const raw = error?.message || String(error || "Ocurrió un error")

  try {
    const parsed = JSON.parse(raw)
    if (typeof parsed?.detail === "string") return traducirMensajeTecnico(parsed.detail)
    if (Array.isArray(parsed?.detail) && parsed.detail.length) {
      const primerError = parsed.detail[0]
      return traducirMensajeTecnico(primerError?.msg, primerError?.loc)
    }
    if (typeof parsed?.mensaje === "string") return traducirMensajeTecnico(parsed.mensaje)
  } catch {
    // No era JSON. Se traduce el texto recibido.
  }

  return traducirMensajeTecnico(raw)
}

export async function apiRequest(url, options = {}) {
  const role = options.role || roleFromUrl(url)
  const token = role ? obtenerTokenPorRol(role) : null

  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {})
  }

  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

// LLAMADA API: comunicación con uno de los backends del sistema.
  const response = await fetch(url, {
    ...options,
    headers
  })

  let data = null
  const contentType = response.headers.get("content-type") || ""

  if (contentType.includes("application/json")) {
    data = await response.json()
  } else {
    data = await response.text()
  }

  if (!response.ok) {
    let message = "Ocurrió un error. Revise los datos ingresados."

    if (typeof data?.detail === "string") message = data.detail
    else if (Array.isArray(data?.detail) && data.detail.length) {
      const primerError = data.detail[0]
      message = traducirMensajeTecnico(primerError?.msg, primerError?.loc)
    }
    else if (typeof data?.mensaje === "string") message = data.mensaje
    else if (typeof data === "string" && data.trim()) message = data

    throw new Error(traducirMensajeTecnico(message))
  }

  return data
}

export async function loginPorRol(correo, password) {
  let ultimoError = "No se pudo iniciar sesión"

  for (const endpoint of LOGIN_ENDPOINTS) {
    try {
      const data = await apiRequest(endpoint.url, {
        method: "POST",
        role: endpoint.role,
        body: JSON.stringify({ correo, password })
      })

      const rol = data.rol || endpoint.role

      if (rol !== endpoint.role) {
        throw new Error("El rol devuelto no coincide con el panel solicitado")
      }

      return {
        ...data,
        rol
      }
    } catch (error) {
      ultimoError = error.message
    }
  }

  throw new Error(ultimoError)
}
