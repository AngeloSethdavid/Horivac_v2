import os
import mysql.connector
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

def get_db_connection():
    try:
        return mysql.connector.connect(
            host=os.getenv('DB_HOST'),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME', 'horivac_internal_db'),
            port=4000,
            use_pure=True,
            ssl_verify_cert=False
        )
    except Exception as e:
        print(f"DATABASE ERROR: {e}")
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