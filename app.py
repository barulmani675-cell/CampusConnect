from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///campusconnect.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Secret Key
app.config['SECRET_KEY'] = 'campusconnectsecret'

# Upload Folder
app.config['UPLOAD_FOLDER'] = 'uploads'

# Initialize Database
db = SQLAlchemy(app)

# User Table
class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(100), unique=True, nullable=False)

    password = db.Column(db.String(100), nullable=False)

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            session['user'] = user.username

            return redirect('/dashboard')

        else:
            return "Invalid Email or Password"

    return render_template('login.html')

# Register Page
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        new_user = User(
            username=username,
            email=email,
            password=password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

# Dashboard Page
@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect('/login')

    return render_template(
        'dashboard.html',
        username=session['user']
    )

# Logout Route
@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/login')

# Notes Page
@app.route('/notes', methods=['GET', 'POST'])
def notes():

    if 'user' not in session:
        return redirect('/login')

    if request.method == 'POST':

        subject = request.form['subject']

        file = request.files['file']

        if file:

            filepath = os.path.join(
                app.config['UPLOAD_FOLDER'],
                file.filename
            )

            file.save(filepath)

    files = os.listdir(app.config['UPLOAD_FOLDER'])

    return render_template(
        'notes.html',
        files=files
    )

# Events Page
@app.route('/events')
def events():

    if 'user' not in session:
        return redirect('/login')

    return render_template('events.html')

# Lost & Found Page
@app.route('/lostfound')
def lostfound():

    if 'user' not in session:
        return redirect('/login')

    return render_template('lostfound.html')

# Community Feed Page
@app.route('/community')
def community():

    if 'user' not in session:
        return redirect('/login')

    return render_template('community.html')

# Run App
if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)