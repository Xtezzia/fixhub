from flask import Flask, render_template, request, redirect
import sqlite3
import uuid

app = Flask(__name__)

#BASE DE DATOS --- IMAGENES
import os
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
#FIN DE BASE DE DATOS --IMAGENES



# Crear base de datos
def init_db():
    conn = sqlite3.connect('fixhub.db')
    c = conn.cursor()
    
    c.execute('''
    CREATE TABLE IF NOT EXISTS autos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        cliente TEXT,
        telefono TEXT,
        auto TEXT,
        placas TEXT,
        descripcion TEXT,
        estado TEXT,
        progreso INTEGER,
        token TEXT
    )
    ''')

    # 🔥 ESTA TE FALTABA
    c.execute('''
    CREATE TABLE IF NOT EXISTS fotos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        auto_id INTEGER,
        ruta TEXT
    )
    ''')

    conn.commit()
    conn.close()

@app.route('/')
def index():
    conn = sqlite3.connect('fixhub.db')
    c = conn.cursor()
    c.execute("SELECT * FROM autos")
    autos = c.fetchall()
    c.execute("SELECT * FROM fotos")
    fotos = c.fetchall()
    conn.close()
    
    return render_template('index.html', autos=autos,fotos=fotos)

@app.route('/agregar', methods=['POST'])
def agregar():
    data = request.form
    token = str(uuid.uuid4())
    
    conn = sqlite3.connect('fixhub.db')
    c = conn.cursor()
    
    c.execute("""
    INSERT INTO autos (cliente, telefono, auto, placas, descripcion, estado, progreso, token)
    VALUES (?, ?, ?, ?, ?, ?,?,?)
    """, (
        data['cliente'],
        data['telefono'],
        data['auto'],
        data['placas'],
        data['descripcion'],
        "En proceso",0,
        token
    ))
    
    conn.commit()
    conn.close()
    
    return redirect('/')

@app.route('/subir_foto/<int:auto_id>', methods=['POST'])
def subir_foto(auto_id):
    file = request.files['foto']
    
    if file:
        filename = secure_filename(file.filename)
        ruta = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(ruta)

        conn = sqlite3.connect('fixhub.db')
        c = conn.cursor()
        c.execute("INSERT INTO fotos (auto_id, ruta) VALUES (?, ?)", (auto_id, ruta))
        conn.commit()
        conn.close()

    return redirect('/')

@app.route('/auto/<int:auto_id>')
def ver_auto(auto_id):
    conn = sqlite3.connect('fixhub.db')
    c = conn.cursor()
    
    # Obtener auto
    c.execute("SELECT * FROM autos WHERE id = ?", (auto_id,))
    auto = c.fetchone()
    
    if not auto:
        return "Auto no encontrado"
    
    # Obtener fotos de ese auto
    c.execute("SELECT * FROM fotos WHERE auto_id = ?", (auto_id,))
    fotos = c.fetchall()
    
    conn.close()
    
    return render_template('auto.html', auto=auto, fotos=fotos)

@app.route('/actualizar_progreso/<int:auto_id>', methods=['POST'])
def actualizar_progreso(auto_id):
    progreso = request.form['progreso']

    conn = sqlite3.connect('fixhub.db')
    c = conn.cursor()

    c.execute("UPDATE autos SET progreso = ? WHERE id = ?", (progreso, auto_id))

    conn.commit()
    conn.close()

    return redirect(f'/auto/{auto_id}')

@app.route('/cliente/<token>')
def cliente(token):
    conn = sqlite3.connect('fixhub.db')
    c = conn.cursor()
    
    # Buscar auto por token
    c.execute("SELECT * FROM autos WHERE token = ?", (token,))
    auto = c.fetchone()
    
    if not auto:
        return "Acceso no válido"
    
    # Fotos
    c.execute("SELECT * FROM fotos WHERE auto_id = ?", (auto[0],))
    fotos = c.fetchall()
    
    conn.close()
    
    return render_template('cliente.html', auto=auto, fotos=fotos)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)