from flask import Flask, request, jsonify
import threading

app = Flask(__name__)

# Simulación de espacio de memoria virtual compartida (0x1000 - 0x1FFF)
memoria_compartida = {
    "direccion": "0x1000",
    "valor": 0,
    "ultimo_escritor": "nodo1 (inicial)"
}
lock = threading.Lock()

@app.route("/memoria", methods=["GET"])
def leer_memoria():
    with lock:
        return jsonify(memoria_compartida), 200

@app.route("/memoria", methods=["POST"])
def escribir_memoria():
    datos = request.get_json()
    with lock:
        memoria_compartida["valor"] = datos.get("valor", memoria_compartida["valor"])
        memoria_compartida["ultimo_escritor"] = datos.get("nodo", "desconocido")
        return jsonify({
            "mensaje": "Memoria actualizada correctamente",
            "estado": memoria_compartida
        }), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)