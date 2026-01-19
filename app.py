import os
import mysql.connector
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

def get_db_connection():
    try:
        # 1. Connect to the server without specifying a database first
        conn = mysql.connector.connect(
            host=os.getenv('gateway01.eu-central-1.prod.aws.tidbcloud.com'),
            user=os.getenv('24cvS1mDaGRVsG1.root'),
            password=os.getenv('BMQlj2bbsbMmSDZJ'),
            port=4000,
            use_pure=True,
            ssl_verify_cert=False
        )
        
        cursor = conn.cursor()
        # 2. Force the creation/use of the database
        cursor.execute("CREATE DATABASE IF NOT EXISTS horivac_internal_db")
        cursor.execute("USE horivac_internal_db")
        
        # 3. Ensure the table exists (This prevents the 'Table doesn't exist' error later)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inventory (
                item_id INT AUTO_INCREMENT PRIMARY KEY,
                item_name VARCHAR(150) NOT NULL,
                serial_number VARCHAR(100) UNIQUE,
                quantity INT DEFAULT 1,
                date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        return conn
    except Exception as e:
        print(f"CRITICAL CONNECTION ERROR: {e}")
        return None

@app.route('/')
def index():
    db = get_db_connection()
    if not db: return "Database Error", 500
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM horivac_internal_db.inventory")
    items = cursor.fetchall()
    db.close()
    return render_template('inventory.html', items=items)

@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        sn = request.form['sn']
        qty = request.form['qty']
        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("INSERT INTO horivac_internal_db.inventory (item_name, serial_number, quantity) VALUES (%s, %s, %s)", (name, sn, qty))
        db.commit()
        db.close()
        return redirect('/')
    return render_template('add_item.html')