/**
 * DOCUMENTACIÓN DEL ARCHIVO: frontend/src/components/QRScanner.jsx
 *
 * Descripción:
 * Componente para escaneo de QR desde cámara.
 *
 * Notas:
 * - Este archivo pertenece al frontend del Proyecto Garita.
 * - Los comentarios explican imports, estados, funciones y renderizado.
 */

// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
import { useEffect, useRef, useState } from "react"
// IMPORTS: componentes, librerías, estilos o utilidades usadas en este archivo.
import { Html5Qrcode } from "html5-qrcode"
import { FaCamera, FaStop } from "react-icons/fa"


// COMPONENTE/FUNCIÓN QRScanner: controla una parte visual o lógica de la interfaz.
function QRScanner({ onDetected }) {
  const scannerRef = useRef(null)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [activo, setActivo] = useState(false)
// ESTADO: guarda información dinámica que cambia mientras el usuario usa la pantalla.
  const [mensaje, setMensaje] = useState("")


// FUNCIÓN/VARIABLE iniciarScanner: maneja estado, eventos, llamadas API o datos de la pantalla.
  const iniciarScanner = async () => {
    setMensaje("")

    try {
      const cameras = await Html5Qrcode.getCameras()

      if (cameras.length === 0) {
        setMensaje("No se encontró ninguna cámara.")
        return
      }

      const cameraId = cameras[0].id

      scannerRef.current = new Html5Qrcode("reader")

      await scannerRef.current.start(
        cameraId,
        {
          fps: 10,
          qrbox: {
            width: 250,
            height: 250,
          },
        },
        (decodedText) => {
          detenerScanner()
          onDetected(decodedText)
        },
        () => {
          // evita spam de errores
        }
      )

      setActivo(true)
    } catch (error) {
      console.error(error)

      setMensaje(
        "No se pudo acceder a la cámara. Revisa permisos del navegador."
      )
    }
  }


// FUNCIÓN/VARIABLE detenerScanner: maneja estado, eventos, llamadas API o datos de la pantalla.
  const detenerScanner = async () => {
    try {
      if (scannerRef.current) {
        await scannerRef.current.stop()
        await scannerRef.current.clear()
      }
    } catch {
      // evita errores visuales
    }

    setActivo(false)
  }

// EFECTO: ejecuta lógica automática al cargar o actualizar el componente.
  useEffect(() => {
// RENDER: estructura visual que se muestra al usuario.
    return () => {
      detenerScanner()
    }
  }, [])

// RENDER: estructura visual que se muestra al usuario.
  return (
    <div className="rounded-3xl border border-slate-200 bg-slate-50 p-5">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-lg font-black text-slate-900">
          Lector QR con cámara
        </h3>

        <button
          type="button"
          onClick={activo ? detenerScanner : iniciarScanner}
          className={`flex items-center gap-2 rounded-2xl px-4 py-2 font-bold text-white ${
            activo ? "bg-red-600" : "bg-orange-700"
          }`}
        >
          {activo ? <FaStop /> : <FaCamera />}
          {activo ? "Detener" : "Escanear QR"}
        </button>
      </div>

      <div
        id="reader"
        className="overflow-hidden rounded-3xl"
      />

      {mensaje && (
        <p className="mt-3 rounded-2xl bg-yellow-100 px-4 py-3 text-sm font-semibold text-yellow-800">
          {mensaje}
        </p>
      )}
    </div>
  )
}

export default QRScanner
