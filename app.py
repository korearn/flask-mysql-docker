from flask import Flask, jsonify
import mysql.connector
import os
import socket

app = Flask(__name__)

# Configuración de la base de datos
db_config = {
    'host': os.getenv('DB_HOST', 'db'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', 'password'),
    'database': os.getenv('DB_NAME', 'mydb')
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('CREATE TABLE IF NOT EXISTS visits (id INT AUTO_INCREMENT PRIMARY KEY, hostname VARCHAR(255), visit_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP)')
    conn.commit()
    cursor.close()
    conn.close()

@app.route('/')
def hello():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Registrar visita
        hostname = socket.gethostname()
        cursor.execute('INSERT INTO visits (hostname) VALUES (%s)', (hostname,))
        conn.commit()
        
        # Obtener contador de visitas
        cursor.execute('SELECT COUNT(*) FROM visits')
        visit_count = cursor.fetchone()[0]
        
        cursor.close()
        conn.close()
        
        return f'🚀 ¡App Docker Compose! | Visitas: {visit_count} | Host: {hostname}'
    
    except Exception as e:
        return f'Error: {str(e)}'

@app.route('/health')
def health():
    return jsonify({'status': 'healthy', 'service': 'webapp'})

@app.route('/visits')
def visits():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM visits ORDER BY visit_time DESC LIMIT 10')
        visits = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({'visits': visits})
    except Exception as e:
        return jsonify({'error': str(e)})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)
