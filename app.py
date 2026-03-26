from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from functools import wraps

app = Flask(__name__)
app.secret_key = 'clinica_medica_secret_key_2024'

def init_db():
    conn = sqlite3.connect('pacientes.db')
    c = conn.cursor()
    
    # Tabla de médicos
    c.execute('''CREATE TABLE IF NOT EXISTS medicos
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  email TEXT UNIQUE,
                  password TEXT)''')
    
    # Insertar médico de prueba si no existe
    c.execute("SELECT * FROM medicos WHERE email = 'doctor@hospital.com'")
    if not c.fetchone():
        c.execute("INSERT INTO medicos (email, password) VALUES (?, ?)",
                  ('doctor@hospital.com', 'med2024'))
    
    # Tabla de pacientes con todos los campos
    c.execute('''CREATE TABLE IF NOT EXISTS pacientes
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  nombre TEXT,
                  edad INTEGER,
                  peso REAL,
                  fecha_nacimiento TEXT,
                  fecha_examen TEXT,
                  presion_arterial TEXT,
                  glucosa REAL,
                  temperatura REAL,
                  frecuencia_cardiaca INTEGER,
                  diagnostico TEXT,
                  tratamiento TEXT,
                  comentarios TEXT,
                  medico_id INTEGER,
                  FOREIGN KEY (medico_id) REFERENCES medicos(id))''')
    
    conn.commit()
    conn.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'medico_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        conn = sqlite3.connect('pacientes.db')
        c = conn.cursor()
        c.execute("SELECT id, email FROM medicos WHERE email = ? AND password = ?",
                  (email, password))
        medico = c.fetchone()
        conn.close()
        if medico:
            session['medico_id'] = medico[0]
            session['medico_email'] = medico[1]
            return redirect(url_for('dashboard'))
        else:
            error = 'Credenciales incorrectas. Use: doctor@hospital.com / med2024'
    return render_template('login.html', error=error)

@app.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html', medico=session['medico_email'])

@app.route('/receta', methods=['GET', 'POST'])
@login_required
def receta():
    if request.method == 'POST':
        # Datos básicos
        nombre = request.form.get('nombre')
        edad = request.form.get('edad')
        peso = request.form.get('peso')
        fecha_nacimiento = request.form.get('fecha_nacimiento')
        fecha_examen = request.form.get('fecha_examen')
        
        # Signos vitales
        presion_arterial = request.form.get('presion_arterial')
        glucosa = request.form.get('glucosa')
        temperatura = request.form.get('temperatura')
        frecuencia_cardiaca = request.form.get('frecuencia_cardiaca')
        
        # Comentarios médicos
        diagnostico = request.form.get('diagnostico')
        tratamiento = request.form.get('tratamiento')
        comentarios = request.form.get('comentarios')
        
        conn = sqlite3.connect('pacientes.db')
        c = conn.cursor()
        c.execute('''INSERT INTO pacientes 
                     (nombre, edad, peso, fecha_nacimiento, fecha_examen,
                      presion_arterial, glucosa, temperatura, frecuencia_cardiaca,
                      diagnostico, tratamiento, comentarios, medico_id)
                     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                  (nombre, int(edad), float(peso), fecha_nacimiento, fecha_examen,
                   presion_arterial, float(glucosa) if glucosa else None,
                   float(temperatura) if temperatura else None,
                   int(frecuencia_cardiaca) if frecuencia_cardiaca else None,
                   diagnostico, tratamiento, comentarios, session['medico_id']))
        conn.commit()
        conn.close()
        return redirect(url_for('historial'))
    
    return render_template('receta.html')

@app.route('/historial')
@login_required
def historial():
    conn = sqlite3.connect('pacientes.db')
    c = conn.cursor()
    c.execute('''SELECT id, nombre, edad, peso, fecha_nacimiento, fecha_examen,
                        presion_arterial, glucosa, temperatura, frecuencia_cardiaca,
                        diagnostico, tratamiento, comentarios
                 FROM pacientes WHERE medico_id = ? ORDER BY id DESC''',
              (session['medico_id'],))
    pacientes = c.fetchall()
    conn.close()
    
    return render_template('historial.html', pacientes=pacientes)

@app.route('/paciente/<int:paciente_id>')
@login_required
def ver_paciente(paciente_id):
    conn = sqlite3.connect('pacientes.db')
    c = conn.cursor()
    c.execute('''SELECT id, nombre, edad, peso, fecha_nacimiento, fecha_examen,
                        presion_arterial, glucosa, temperatura, frecuencia_cardiaca,
                        diagnostico, tratamiento, comentarios
                 FROM pacientes WHERE id = ? AND medico_id = ?''',
              (paciente_id, session['medico_id']))
    paciente = c.fetchone()
    conn.close()
    
    if paciente:
        return render_template('paciente_detalle.html', paciente=paciente)
    else:
        return redirect(url_for('historial'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    print("=" * 50)
    print("Servidor iniciado en http://127.0.0.1:5000")
    print("Credenciales: doctor@hospital.com / med2024")
    print("=" * 50)
    app.run(debug=True) 