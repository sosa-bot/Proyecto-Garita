/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/App.jsx
 *
 * Descripción:
 * Componente raíz que carga el enrutador principal.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
import { useEffect, useState } from "react"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import AppRouter from "./router/AppRouter"


// COMPONENTE/FUNCIÓN CustomCursor: controla una parte visual o lógica de la interfaz.
function CustomCursor() {
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [pos, setPos] = useState({ x: -100, y: -100 })

// EFECTO: ejecuta lógica automática al cargar o actualizar el componente.
  useEffect(() => {

// FUNCIÓN/VARIABLE move: maneja estado, eventos, llamadas API o datos de la pantalla.
    const move = (e) => setPos({ x: e.clientX, y: e.clientY })
    window.addEventListener("mousemove", move)
// RENDER: estructura visual que se muestra al usuario.
    return () => window.removeEventListener("mousemove", move)
  }, [])

  return <div className="custom-cursor" style={{ left: pos.x, top: pos.y }} />
}


// COMPONENTE/FUNCIÓN App: controla una parte visual o lógica de la interfaz.
function App() {
// RENDER: estructura visual que se muestra al usuario.
  return (
    <>
      <CustomCursor />
      <AppRouter />
    </>
  )
}

export default App
