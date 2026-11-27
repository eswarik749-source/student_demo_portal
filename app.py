
from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

# Database connection
def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="student_portal"
    )

# Student Registration
@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    name = data.get('name')
    roll_no = data.get('roll_no')
    department = data.get('department')
    email = data.get('email')
    password = data.get('password')

    if not all([name, roll_no, department, email, password]):
        return jsonify({"message": "All fields are required!"}), 400

    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            "SELECT id FROM students WHERE email=%s OR roll_no=%s",
            (email, roll_no)
        )

        if cursor.fetchone():
            return jsonify({
                "message": "Email or Roll Number already registered!"
            }), 409

        hashed_password = generate_password_hash(password)

        cursor.execute(
            """INSERT INTO students
            (name, roll_no, department, email, password)
            VALUES (%s, %s, %s, %s, %s)""",
            (name, roll_no, department, email, hashed_password)
        )

        db.commit()

        return jsonify({
            "message": "Student Registration Successful!"
        }), 201

    except mysql.connector.Error as e:
        db.rollback()
        return jsonify({"message": "Database error occurred!"}), 500

    finally:
        cursor.close()
        db.close()


# Student Login
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({"message": "All fields are required!"}), 400

    db = get_db()
    cursor = db.cursor()

    try:
        cursor.execute(
            """SELECT name, roll_no, department, email, password
            FROM students WHERE email=%s""",
            (email,)
        )

        student = cursor.fetchone()

        if student and check_password_hash(student[4], password):
            return jsonify({
                "message": "Login Successful!",
                "student": {
                    "name": student[0],
                    "roll_no": student[1],
                    "department": student[2],
                    "email": student[3]
                }
            }), 200

        return jsonify({
            "message": "Invalid Email or Password!"
        }), 401

    finally:
        cursor.close()
        db.close()


# Home route
@app.route('/')
def home():
    return "Student Portal Backend Running Successfully!"


if __name__ == '__main__':
    app.run(debug=True, port=5000)
