from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3

app = Flask(__name__)
app.secret_key = 'frank_super_secret_key_2026'

def get_db_connection():
    conn = sqlite3.connect('diabetes_system.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return redirect(url_for('login'))

# 1. MFUMO WA LOGIN WA PAMOJA
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']
        
        conn = get_db_connection()
        if role == 'admin':
            user = conn.execute('SELECT * FROM admins WHERE email = ? AND password = ?', (email, password)).fetchone()
            if user:
                session['user_id'] = user['id']
                session['role'] = 'admin'
                session['name'] = user['name']
                conn.close()
                return redirect(url_for('admin_dashboard'))
        elif role == 'doctor':
            user = conn.execute('SELECT * FROM doctors WHERE email = ? AND password = ?', (email, password)).fetchone()
            if user:
                session['user_id'] = user['id']
                session['role'] = 'doctor'
                session['name'] = user['name']
                conn.close()
                return redirect(url_for('doctor_dashboard'))
        elif role == 'patient':
            user = conn.execute('SELECT * FROM patients WHERE email = ? AND password = ?', (email, password)).fetchone()
            if user:
                session['user_id'] = user['id']
                session['role'] = 'patient'
                session['name'] = user['name']
                conn.close()
                return redirect(url_for('patient_dashboard'))
                
        conn.close()
        return render_template('login.html', error="Majaribio yamefeli! Angalia Email, Password au Role yako.")
        
    return render_template('login.html')

# 2. ADMIN DASHBOARD
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    patients = conn.execute('SELECT * FROM patients').fetchall()
    doctors = conn.execute('SELECT * FROM doctors').fetchall()
    history = conn.execute('''
        SELECT p.name as p_name, d.name as d_name, m.sugar_level, m.prescription, m.date_created 
        FROM medical_records m
        JOIN patients p ON m.patient_id = p.id
        JOIN doctors d ON m.doctor_id = d.id
        ORDER BY m.date_created DESC
    ''').fetchall()
    conn.close()
    return render_template('admin.html', patients=patients, doctors=doctors, history=history)

@app.route('/register_patient', methods=['POST'])
def register_patient():
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    conn.execute('INSERT INTO patients (name, email, dob, gender, address, disease_type, password) VALUES (?, ?, ?, ?, ?, ?, ?)',
                 (request.form['name'], request.form['email'], request.form['dob'], request.form['gender'], request.form['address'], request.form['disease_type'], request.form['password']))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/register_doctor', methods=['POST'])
def register_doctor():
    if 'role' not in session or session['role'] != 'admin':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    conn.execute('INSERT INTO doctors (name, email, specialization, phone, password) VALUES (?, ?, ?, ?, ?)',
                 (request.form['name'], request.form['email'], request.form['specialization'], request.form['phone'], request.form['password']))
    conn.commit()
    conn.close()
    return redirect(url_for('admin_dashboard'))

# 3. DOCTOR DASHBOARD
@app.route('/doctor_dashboard')
def doctor_dashboard():
    if 'role' not in session or session['role'] != 'doctor':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    patients = conn.execute('SELECT * FROM patients').fetchall()
    conn.close()
    return render_template('doctor.html', patients=patients)

@app.route('/prescribe', methods=['POST'])
def prescribe():
    if 'role' not in session or session['role'] != 'doctor':
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    conn.execute('INSERT INTO medical_records (patient_id, doctor_id, sugar_level, prescription) VALUES (?, ?, ?, ?)',
                 (request.form['patient_id'], session['user_id'], request.form['sugar_level'], request.form['prescription']))
    conn.commit()
    conn.close()
    return redirect(url_for('doctor_dashboard'))

# 4. PATIENT DASHBOARD
@app.route('/patient_dashboard')
def patient_dashboard():
    if 'role' not in session or session['role'] != 'patient':
        return redirect(url_for('login'))
        
    patient_id = session['user_id']
    conn = get_db_connection()
    records = conn.execute('''
        SELECT m.sugar_level, m.prescription, m.date_created, d.name as doc_name 
        FROM medical_records m
        JOIN doctors d ON m.doctor_id = d.id
        WHERE m.patient_id = ? ORDER BY m.date_created DESC
    ''', (patient_id,)).fetchall()
    
    # Tafuta daktari wa kwanza kwenye mfumo kwa ajili ya kuchat naye
    doc = conn.execute('SELECT * FROM doctors LIMIT 1').fetchone()
    doc_id = doc['id'] if doc else 0
    doc_name = doc['name'] if doc else "Daktari"
    
    latest_record = records[0] if records else None
    conn.close()
    return render_template('patient.html', records=records, latest=latest_record, doc_id=doc_id, doc_name=doc_name)

# 5. MFUMO WA LIVE CHAT (API)
@app.route('/send_message', methods=['POST'])
def send_message():
    if 'user_id' not in session:
        return jsonify({"status": "error"}), 403
    conn = get_db_connection()
    conn.execute('INSERT INTO messages (sender_id, receiver_id, sender_role, message) VALUES (?, ?, ?, ?)',
                 (session['user_id'], request.form['receiver_id'], session['role'], request.form['message']))
    conn.commit()
    conn.close()
    return jsonify({"status": "success"})

@app.route('/get_messages/<int:partner_id>', methods=['GET'])
def get_messages(partner_id):
    if 'user_id' not in session:
        return jsonify([]), 403
    my_id = session['user_id']
    conn = get_db_connection()
    messages = conn.execute('''
        SELECT * FROM messages 
        WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)
        ORDER BY timestamp ASC
    ''', (my_id, partner_id, partner_id, my_id)).fetchall()
    conn.close()
    return jsonify([dict(m) for m in messages])

# 6. BADILI PASSWORD
@app.route('/change_password', methods=['POST'])
def change_password():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    if session['role'] == 'admin':
        conn.execute('UPDATE admins SET password = ? WHERE id = ?', (request.form['new_password'], session['user_id']))
    elif session['role'] == 'doctor':
        conn.execute('UPDATE doctors SET password = ? WHERE id = ?', (request.form['new_password'], session['user_id']))
    elif session['role'] == 'patient':
        conn.execute('UPDATE patients SET password = ? WHERE id = ?', (request.form['new_password'], session['user_id']))
    conn.commit()
    conn.close()
    return jsonify({"status": "success", "message": "Neno lako la siri (Password) limesasishwa!"})

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)