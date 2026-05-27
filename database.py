import sqlite3

def init_db():
    conn = sqlite3.connect('diabetes_system.db')
    cursor = conn.cursor()
    
    # 1. Meza ya Admin
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # 2. Meza ya Madaktari
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            specialization TEXT NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # 3. Meza ya Wagonjwa
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            dob TEXT NOT NULL,
            gender TEXT NOT NULL,
            address TEXT NOT NULL,
            disease_type TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    
    # 4. Meza ya Rekodi za Matibabu (Sugar Levels & Prescriptions)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medical_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER,
            doctor_id INTEGER,
            sugar_level REAL NOT NULL,
            prescription TEXT NOT NULL,
            date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(patient_id) REFERENCES patients(id),
            FOREIGN KEY(doctor_id) REFERENCES doctors(id)
        )
    ''')
    
    # 5. Meza ya Meseji (Chat ya Daktari na Mgonjwa)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            sender_role TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Weka Admin wa kwanza kabisa wa kuanzia mfumo
    cursor.execute("SELECT * FROM admins WHERE email='admin@system.com'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO admins (name, email, password) VALUES ('Frank John', 'admin@system.com', 'admin123')")
        
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database na Tables zote 5 zimetengenezwa kikamilifu!")