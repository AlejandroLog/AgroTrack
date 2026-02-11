from flask import Flask, jsonify
import requests
import cv2
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

app = Flask(__name__)

# IP de tu teléfono con el puerto de IP Webcam
IP_TELEFONO = "10.186.133.13:8080" 

# Ruta al modelo generado en la etapa de entrenamiento
MODELO_PATH = "modelos_entrenados/clasificador_madurez.keras"

# Etiquetas en orden alfabético para coincidir con tus carpetas
CLASES = ['maduro', 'semimaduro', 'verde'] 

# Carga inicial del modelo
print("Cargando modelo de Inteligencia Artificial...")
try:
    model = tf.keras.models.load_model(MODELO_PATH)
    print("Modelo cargado exitosamente.")
except Exception as e:
    print(f"Error al cargar el modelo: {e}")

@app.route("/analizar", methods=["GET"])
def analizar():
    try:
        # 1. Obtener la captura desde la App IP Webcam
        print("Solicitando captura al telefono...")
        # Usamos /shot.jpg que es la ruta correcta para esta app
        url_camara = f"http://{IP_TELEFONO}/shot.jpg"
        resp = requests.get(url_camara, timeout=10)
        
        if resp.status_code != 200:
            return jsonify({"status": "error", "message": "El telefono no respondio correctamente"}), 500

        # Convertir bytes a formato de imagen OpenCV
        img_arr = np.array(bytearray(resp.content), dtype=np.uint8)
        img = cv2.imdecode(img_arr, -1)

        # Validación de seguridad para evitar errores de procesamiento
        if img is None or img.size == 0:
            print("Error: Se recibio una imagen vacia.")
            return jsonify({"status": "error", "message": "Imagen de camara invalida"}), 500

        # 2. Preprocesamiento (Ajuste para MobileNetV2)
        img_resized = cv2.resize(img, (224, 224))
        x = np.expand_dims(img_resized, axis=0)
        x = preprocess_input(x.astype(np.float32))

        # 3. Predicción de la IA
        print("Realizando analisis de madurez...")
        preds = model.predict(x)
        idx = np.argmax(preds)
        confianza = float(preds[0][idx])
        
        resultado = CLASES[idx]
        print(f"Analisis finalizado: {resultado} ({confianza*100:.2f}%)")

        return jsonify({
            "status": "success",
            "clase": resultado,
            "confianza": confianza
        })

    except requests.exceptions.RequestException as e:
        print(f"Error de red: {str(e)}")
        return jsonify({"status": "error", "message": "No se pudo conectar con el telefono"}), 500
        
    except Exception as e:
        print(f"Error interno: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/", methods=["GET"])
def home():
    return "Servidor AgroTrack (Modo Telefono) activo en puerto 5001."

if __name__ == "__main__":
    # Usamos el puerto 5001 para evitar bloqueos del sistema
    print("Iniciando servidor local en puerto 5001...")
    app.run(host="0.0.0.0", port=5001)