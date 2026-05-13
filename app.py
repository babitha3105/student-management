from flask import Flask, render_template, request,redirect,session
import sqlite3
app = Flask(__name__)
app.secret_key = "mysecretkey"

@app.route('/')
def login_page():
    return render_template("login.html")                                #home login


@app.route('/login', methods=['POST'])
def login():

    username = request.form['username']
    password = request.form['password']

    # simple hardcoded login
    if username == "admin" and password == "1234":

        session['user'] = username

        return redirect('/students')                              #login logic

    else:
        return "Invalid Username or Password"

@app.route('/add')
def add_student_page():
    return render_template("addstudent.html")

# 👉 HANDLE FORM DATA
@app.route('/submit', methods=['POST'])
def submit_student():
    name = request.form['name']
    age = request.form['age']
    course = request.form['course']

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()                                              #add student

    # insert data
    cur.execute("INSERT INTO students (name, age, course) VALUES (?, ?, ?)",
                (name, age, course))

    conn.commit()
    conn.close()

    return "Student saved to database successfully!"

@app.route('/students')
def view_students():

    # login protection
    if 'user' not in session:
        return redirect('/')

    search = request.args.get('search')

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()

    # if user searched
    if search:

        cur.execute("""
            SELECT * FROM students
            WHERE name LIKE ?
        """, ('%' + search + '%',))

    else:

        cur.execute("SELECT * FROM students")

    students = cur.fetchall()

    conn.close()

    return render_template("students.html", students=students)
    
@app.route('/delete/<int:id>')
def deletestudent(id):
    conn=sqlite3.connect('students.db')
    cur=conn.cursor()
    cur.execute("DELETE FROM students WHERE id = ?", (id,))
    conn.commit()
    conn.close()                                                          #delete 
    return redirect('/students')

@app.route('/edit/<int:id>')
def edit_student(id):

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()

    cur.execute("SELECT * FROM students WHERE id = ?", (id,))
                                                                                
    student = cur.fetchone()

    conn.close()

    return render_template("editstudent.html", student=student)

@app.route('/update/<int:id>', methods=['POST'])
def update_student(id):

    name = request.form['name']
    age = request.form['age']
    course = request.form['course']

    conn = sqlite3.connect("students.db")
    cur = conn.cursor()                                                           #edit
    cur.execute("""
        UPDATE students
        SET name = ?, age = ?, course = ?
        WHERE id = ?
    """, (name, age, course, id))

    conn.commit()
    conn.close()

    return redirect('/students')


@app.route('/logout')
def logout():

    session.pop('user', None)                                                                    #logout
    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)
