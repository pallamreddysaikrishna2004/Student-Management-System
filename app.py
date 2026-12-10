from flask import Flask, render_template, request, redirect
from flask import session
import sqlite3
from sqlite3 import IntegrityError

app = Flask(__name__)
app.secret_key = 'your_secret_key'

def get_db():
    conn = sqlite3.connect('students.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    if 'logged_in' not in session:
        return redirect('/login')
    db = get_db()
    students = db.execute('SELECT * FROM students').fetchall()
    db.close()
    return render_template('index.html', students=students)

@app.route('/courses')
def courses():
    if 'logged_in' not in session:
        return redirect('/login')
    db = get_db()
    courses = db.execute('SELECT courses.id, courses.name, COUNT(students.id) AS student_count FROM courses LEFT JOIN students ON courses.name = students.course GROUP BY courses.name').fetchall()
    db.close()
    return render_template('courses.html', courses=courses)
@app.route('/dashboard')
def dashboard():
    if 'logged_in' not in session:
        return redirect('/login')
    db = get_db()
    s_count = db.execute('SELECT COUNT(*) FROM students').fetchone()[0]
    try:
        c_count = db.execute('SELECT COUNT(*) FROM courses').fetchone()[0]
    except:
        c_count = 0
    rec_students = db.execute('SELECT name, roll FROM students ORDER BY id DESC LIMIT 5').fetchall()
    db.close()
    return render_template('dashboard.html', total_students=s_count, total_courses=c_count, recent_students=rec_students)

@app.route('/add', methods=['POST'])
def add():
    name = request.form.get('name')
    roll = request.form.get('roll')
    course = request.form.get('course')
    if name and roll and course:
        db = get_db()
        db.execute('INSERT INTO students (name, roll, course) VALUES (?, ?, ?)', (name, roll, course))
        db.commit()
        db.close()
    return redirect('/')

@app.route('/add_course', methods=['POST'])
def add_course():
    name = request.form.get('course_name')
    if name:
        db = get_db()
        try:
            db.execute('INSERT INTO courses (name) VALUES (?)', (name,))
            db.commit()
        except IntegrityError:
            pass
        finally:
            db.close()
    return redirect('/courses')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    db = get_db()
    if request.method == 'POST':
        name = request.form.get('name')
        roll = request.form.get('roll')
        course = request.form.get('course')
        db.execute('UPDATE students SET name = ?, roll = ?, course = ? WHERE id = ?', (name, roll, course, id))
        db.commit()
        db.close()
        return redirect('/')
    student = db.execute('SELECT * FROM students WHERE id = ?', (id,)).fetchone()
    db.close()
    return render_template('edit.html', student=student)

@app.route('/delete/<int:id>')
def delete(id):
    db = get_db()
    db.execute('DELETE FROM students WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form['username'] == 'Sai Krishna Reddy' and request.form['password'] == 'Sai123':
            session['logged_in'] = True
            return redirect('/')
        else:
            error = 'Invalid Credentials. Please try again.'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect('/login')
@app.route('/delete_course/<int:id>')
def delete_course(id):
    db = get_db()
    db.execute('DELETE FROM courses WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect('/courses')
if __name__ == '__main__':
    app.run(debug=True)
