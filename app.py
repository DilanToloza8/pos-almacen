import sqlite3
import webbrowser
from threading import Timer
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)
DB_NAME = "almacen.db"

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
    else:
        return jsonify({"encontrado": False, "codigo": codigo})

@app.route('/api/producto', methods=['POST'])
def guardar_producto():
    datos = request.json
    codigo = datos.get('codigo').strip()
    nombre = datos.get('nombre').strip()
    precio = int(datos.get('precio'))

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    # INSERT OR REPLACE sirve tanto para crear uno nuevo como para editar el precio
    cursor.execute('''
        INSERT OR REPLACE INTO productos (codigo, nombre, precio)
        VALUES (?, ?, ?)
    ''', (codigo, nombre, precio))
    conn.commit()
    conn.close()
    
    return jsonify({"ok": True, "codigo": codigo, "nombre": nombre, "precio": precio})

def abrir_navegador():
    webbrowser.open_new("http://127.0.0.1:5000")

if __name__ == '__main__':
    init_db()
    # Abre el navegador automáticamente 1 segundo después de iniciar
    Timer(1, abrir_navegador).start()
    app.run(debug=False, port=5000)