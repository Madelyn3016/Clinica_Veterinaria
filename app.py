from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Configuración de la base de datos
def get_db():
    conn = sqlite3.connect('veterinaria.db')
    conn.row_factory = sqlite3.Row
    return conn

# Inicializar la base de datos (ejecutar solo una vez)
def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.executescript('''
        CREATE TABLE IF NOT EXISTS dueños (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL
        );  

        CREATE TABLE IF NOT EXISTS mascotas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            especie TEXT NOT NULL,
            raza TEXT,
            edad INTEGER,
            dueño_id INTEGER,
            FOREIGN KEY (dueño_id) REFERENCES dueños(id)
        );

        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            descripcion TEXT,
            estado TEXT DEFAULT 'pendiente',
            mascota_id INTEGER,
            veterinario TEXT,
            FOREIGN KEY (mascota_id) REFERENCES mascotas(id)
        );
        
        CREATE TABLE IF NOT EXISTS tratamientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            descripcion TEXT,
            duracion INTEGER,
            costo REAL,
            mascota_id INTEGER,
            FOREIGN KEY (mascota_id) REFERENCES mascotas(id)
        );
    ''')
    conn.commit()
    conn.close()

# Rutas principales
@app.route('/')
def index():
    return render_template('index.html')

# Rutas para Mascotas
@app.route('/mascotas')
def listar_mascotas():
    conn = get_db()
    mascotas = conn.execute('''
        SELECT m.*, d.nombre as dueño_nombre 
        FROM mascotas m
        LEFT JOIN dueños d ON m.dueño_id = d.id
    ''').fetchall()
    conn.close()
    return render_template('mascotas.html', mascotas=mascotas)

@app.route('/mascotas/nuevo', methods=['GET', 'POST'])
def nuevo_paciente():
    if request.method == 'POST':
        nombre = request.form['nombre']
        especie = request.form['especie']
        raza = request.form['raza']
        edad = request.form['edad']
        dueño_id = request.form['dueño_id']
        
        conn = get_db()
        conn.execute('''
            INSERT INTO mascotas (nombre, especie, raza, edad, dueño_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (nombre, especie, raza, edad, dueño_id))
        conn.commit()
        conn.close()
        return redirect(url_for('listar_mascotas'))
    
    conn = get_db()
    dueños = conn.execute('SELECT * FROM dueños').fetchall()
    conn.close()
    return render_template('nueva_mascota.html', dueños=dueños)

# Rutas para Citas
@app.route('/citas')
def listar_citas():
    conn = get_db()
    citas = conn.execute('''
        SELECT c.*, m.nombre as mascota_nombre 
        FROM citas c
        LEFT JOIN mascotas m ON c.mascota_id = m.id
    ''').fetchall()
    conn.close()
    return render_template('citas.html', citas=citas)

@app.route('/citas/nueva', methods=['GET', 'POST'])
def nueva_cita():
    if request.method == 'POST':
        fecha = request.form['fecha']
        hora = request.form['hora']
        descripcion = request.form['descripcion']
        mascota_id = request.form['mascota_id']
        veterinario = request.form['veterinario']
        
        conn = get_db()
        conn.execute('''
            INSERT INTO citas (fecha, hora, descripcion, mascota_id, veterinario)
            VALUES (?, ?, ?, ?, ?)
        ''', (fecha, hora, descripcion, mascota_id, veterinario))
        conn.commit()
        conn.close()
        return redirect(url_for('listar_citas'))
    
    conn = get_db()
    mascotas = conn.execute('SELECT * FROM mascotas').fetchall()
    conn.close()
    return render_template('nueva_cita.html', mascotas=mascotas)

# Rutas para Tratamientos
@app.route('/tratamientos')
def listar_tratamientos():
    conn = get_db()
    tratamientos = conn.execute('''
        SELECT t.*, m.nombre as mascota_nombre 
        FROM tratamientos t
        LEFT JOIN mascotas m ON t.mascota_id = m.id
    ''').fetchall()
    conn.close()
    return render_template('tratamiento.html', tratamientos=tratamientos)

@app.route('/tratamientos/nuevo', methods=['GET', 'POST'])
def nuevo_tratamiento():
    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        duracion = request.form['duracion']
        costo = request.form['costo']
        mascota_id = request.form['mascota_id']
        
        conn = get_db()
        conn.execute('''
            INSERT INTO tratamientos (nombre, descripcion, duracion, costo, mascota_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (nombre, descripcion, duracion, costo, mascota_id))
        conn.commit()
        conn.close()
        return redirect(url_for('listar_tratamientos'))
    
    conn = get_db()
    mascotas = conn.execute('SELECT * FROM mascotas').fetchall()
    conn.close()
    return render_template('nuevo_tratamiento.html', mascotas=mascotas)

@app.route('/dueños')
def listar_dueños():
    conn = get_db()
    dueños = conn.execute('SELECT * FROM dueños').fetchall()
    conn.close()
    return render_template('dueños.html', dueños=dueños)

@app.route('/dueños/nuevo', methods=['GET', 'POST'])
def nuevo_dueno():
    if request.method == 'POST':
        nombre = request.form['nombre']
        telefono = request.form['telefono']
        
        conn = get_db()
        conn.execute('''
            INSERT INTO dueños (nombre, telefono)
            VALUES (?, ?)
        ''', (nombre, telefono))
        conn.commit()
        conn.close()
        return redirect(url_for('listar_dueños'))
    
    return render_template('nuevo_dueño.html')

if __name__ == '__main__':
    init_db()  
    app.run(debug=True)