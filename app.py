from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Student

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'  # Replace with a strong random string
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Initialize database
with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'], method='pbkdf2:sha256')
        user = User(username=username, password=password)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    students = Student.query.all()
    return render_template('dashboard.html', students=students)

@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        student_id = request.form['student_id']
        name = request.form['name']
        department = request.form['department']
        email = request.form['email']
        if Student.query.filter_by(student_id=student_id).first():
            flash('Student ID already exists')
        elif Student.query.filter_by(email=email).first():
            flash('Email already in use')
        else:
            student = Student(student_id=student_id, name=name, department=department, email=email)
            db.session.add(student)
            db.session.commit()
            flash('Student added successfully')
            return redirect(url_for('dashboard'))
    return render_template('add_student.html')

@app.route('/update/<int:id>', methods=['GET', 'POST'])
@login_required
def update_student(id):
    student = Student.query.get_or_404(id)
    if request.method == 'POST':
        student.student_id = request.form['student_id']
        student.name = request.form['name']
        student.department = request.form['department']
        student.email = request.form['email']
        if Student.query.filter_by(student_id=student.student_id).filter(Student.id != id).first():
            flash('Student ID already exists')
        elif Student.query.filter_by(email=student.email).filter(Student.id != id).first():
            flash('Email already in use')
        else:
            db.session.commit()
            flash('Student updated successfully')
            return redirect(url_for('dashboard'))
    return render_template('update_student.html', student=student)

@app.route('/delete/<int:id>')
@login_required
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    flash('Student deleted successfully')
    return redirect(url_for('dashboard'))

@app.route('/search', methods=['GET'])
@login_required
def search():
    query = request.args.get('query')
    students = Student.query.filter(
        (Student.name.ilike(f'%{query}%')) | (Student.student_id.ilike(f'%{query}%'))
    ).all()
    return render_template('view_students.html', students=students)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)