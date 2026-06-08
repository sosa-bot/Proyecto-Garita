/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/utils/auth.js
 *
 * Descripción:
 * Funciones auxiliares para guardar, leer y limpiar sesión/token en el frontend.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

const TOKEN_KEYS = {
  ADMIN: "admin_token",
  VECINO: "vecino_token",
  AGENTE: "garita_token"
}

const USER_KEYS = {
  ADMIN: "admin_user",
  VECINO: "vecino_user",
  AGENTE: "garita_user_data"
}

export function tokenKeyForRole(role) {
  return TOKEN_KEYS[role] || "garita_token"
}

export function userKeyForRole(role) {
  return USER_KEYS[role] || "garita_user_data"
}

export function guardarSesion(data) {
  const rol = data.rol
  const tokenKey = tokenKeyForRole(rol)
  const userKey = userKeyForRole(rol)

// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  localStorage.setItem(tokenKey, data.access_token)
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  localStorage.setItem(`${tokenKey}_role`, rol)
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  localStorage.setItem(userKey, JSON.stringify({
    usuario_id: data.usuario_id || data.id || null,
    nombre: data.nombre || "Usuario",
    correo: data.correo || "",
    rol
  }))

  // Sesión activa solo para mostrar la barra superior y redirigir después del login.
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  localStorage.setItem("garita_active_role", rol)
}

export function obtenerSesion(role = null) {
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  const rolBuscado = role || localStorage.getItem("garita_active_role")
  const tokenKey = tokenKeyForRole(rolBuscado)
  const userKey = userKeyForRole(rolBuscado)

// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  const token = localStorage.getItem(tokenKey)
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  const rol = localStorage.getItem(`${tokenKey}_role`) || rolBuscado
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  const userRaw = localStorage.getItem(userKey)

  let user = null

  try {
    user = userRaw ? JSON.parse(userRaw) : null
  } catch {
    user = null
  }

  return { token, rol, user }
}

export function obtenerTokenPorRol(role) {
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  return localStorage.getItem(tokenKeyForRole(role))
}

export function cerrarSesion(role = null) {
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  const rolBuscado = role || localStorage.getItem("garita_active_role")

  if (rolBuscado && TOKEN_KEYS[rolBuscado]) {
    const tokenKey = tokenKeyForRole(rolBuscado)
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
    localStorage.removeItem(tokenKey)
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
    localStorage.removeItem(`${tokenKey}_role`)
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
    localStorage.removeItem(userKeyForRole(rolBuscado))
  } else {
    Object.values(TOKEN_KEYS).forEach((key) => {
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
      localStorage.removeItem(key)
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
      localStorage.removeItem(`${key}_role`)
    })
// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
    Object.values(USER_KEYS).forEach((key) => localStorage.removeItem(key))
  }

// SESIÓN LOCAL: guarda o lee datos de sesión/token en el navegador.
  localStorage.removeItem("garita_active_role")
}
