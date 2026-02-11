import subprocess
import time
import sys
import os

def lanzar_todo():
    print("--- AGROTRACK: INICIANDO SISTEMA ---")
    
    # 1. Obtener la ruta del ejecutable de Python que estás usando
    python_exe = sys.executable

    # 2. Iniciar el Servidor Backend (Capa 2)
    print("Lanzando Servidor Backend (IA)...")
    # stdout=None permite que veas los mensajes del servidor en la misma consola
    servidor = subprocess.Popen([python_exe, "servidor_backend.py"])

    # 3. Esperar a que el modelo se cargue (ajusta los segundos si tu PC es lenta)
    print("Esperando 5 segundos a que la IA cargue el modelo...")
    time.sleep(5)

    # 4. Iniciar la Interfaz de Usuario (Capa 3)
    print("Lanzando Interfaz de Usuario AgroTrack...")
    try:
        # Esto bloquea el script hasta que cierres la interfaz
        subprocess.run([python_exe, "interfaz_usuario.py"])
    except KeyboardInterrupt:
        pass
    finally:
        # 5. Al cerrar la interfaz, detenemos el servidor automáticamente
        print("\nCerrando sistema AgroTrack...")
        servidor.terminate()

if __name__ == "__main__":
    lanzar_todo()