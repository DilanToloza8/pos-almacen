import os
import sys
import sqlite3
import threading
import webview
from flask import Flask, render_template, request, jsonify

if getattr(sys, 'frozen', False):
    EXE_DIR = os.path.dirname(sys.executable)
    TEMPLATE_DIR = os.path.join(sys._MEIPASS, 'templates')
    STATIC_DIR = os.path.join(sys._MEIPASS, 'static')
    # Si app.exe está en dist/app, sube dos niveles hasta la raíz del proyecto
    PROJECT_ROOT = os.path.abspath(os.path.join(EXE_DIR, "..", ".."))
else:
    PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
    TEMPLATE_DIR = os.path.join(PROJECT_ROOT, 'templates')
    STATIC_DIR = os.path.join(PROJECT_ROOT, 'static')

app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)
DB_NAME = os.path.join(PROJECT_ROOT, "almacen.db")


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            codigo TEXT PRIMARY KEY,
            nombre TEXT NOT NULL,
            precio INTEGER NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/producto/<codigo>', methods=['GET'])
def obtener_producto(codigo):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT codigo, nombre, precio FROM productos WHERE codigo = ?", (codigo,))
    fila = cursor.fetchone()
    conn.close()

    if fila:
        return jsonify({"encontrado": True, "codigo": fila[0], "nombre": fila[1], "precio": fila[2]})
    return jsonify({"encontrado": False, "codigo": codigo})


@app.route('/api/producto', methods=['POST'])
def guardar_producto():
    datos = request.json or {}
    codigo = str(datos.get('codigo', '')).strip()
    nombre = str(datos.get('nombre', '')).strip()
    precio = int(datos.get('precio', 0))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT OR REPLACE INTO productos (codigo, nombre, precio)
        VALUES (?, ?, ?)
    ''', (codigo, nombre, precio))
    conn.commit()
    conn.close()

    return jsonify({"ok": True, "codigo": codigo, "nombre": nombre, "precio": precio})


def iniciar_servidor():
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)


def al_cerrar():
    # Cierra todo el proceso de inmediato al cerrar la ventana principal
    os._exit(0)


if __name__ == '__main__':
    init_db()
    servidor = threading.Thread(target=iniciar_servidor, daemon=True)
    servidor.start()

    ventana = webview.create_window(
        title="Caja Almacén",
        url="http://127.0.0.1:5000",
        width=1200,
        height=760,
        min_size=(900, 600)
    )
    ventana.events.closing += al_cerrar
    webview.start()