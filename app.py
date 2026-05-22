from reportlab.pdfgen import canvas
from flask import Flask, render_template, request, redirect,session
import os
import random
import sqlite3

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "1234":
            return render_template('dashboard.html')

    return render_template('login.html')


@app.route('/add_question', methods=['GET', 'POST'])
def add_question():

    if request.method == 'POST':

        subject = request.form['subject']
        unit = request.form['unit']
        difficulty = request.form['difficulty']
        question = request.form['question']

        conn = sqlite3.connect('exam.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO questions(subject, unit, difficulty, question) VALUES (?, ?, ?, ?)",
            (subject, unit, difficulty, question)
        )

        conn.commit()
        conn.close()

        return "Question Saved"

    return render_template('add_question.html')

@app.route('/view_questions')
def view_questions():

    conn = sqlite3.connect('exam.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM questions")
    data = cursor.fetchall()

    conn.close()

    return render_template(
        'view_questions.html',
        questions=data
    )

@app.route('/generate_paper', methods=['GET', 'POST'])
def generate_paper():

    if request.method == 'POST':

        subject = request.form['subject']
        difficulty = request.form['difficulty']
        count = request.form['count']

        conn = sqlite3.connect('exam.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT question FROM questions WHERE subject=? AND difficulty=? ORDER BY RANDOM() LIMIT ?",
            (subject, difficulty, int(count))
        )

        questions = cursor.fetchall()

        conn.close()

        return render_template(
            'paper.html',
            questions=questions,
            subject=subject
        )

    return render_template('generate.html')


@app.route('/download_pdf')
def download_pdf():

    conn = sqlite3.connect('exam.db')
    cursor = conn.cursor()

    cursor.execute("SELECT question FROM questions")
    questions = cursor.fetchall()

    conn.close()

    pdf = canvas.Canvas("question_paper.pdf")

    pdf.setTitle("Question Paper")

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(180, 800, "ABC College")

    pdf.setFont("Helvetica-Bold", 15)
    pdf.drawString(150, 770, "AI Exam Paper Generator")

    pdf.line(50, 750, 550, 750)

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, 725, "Subject: Python")
    pdf.drawString(350, 725, "Time: 3 Hours")
    pdf.drawString(50, 705, "Max Marks: 50")

    pdf.line(50, 690, 550, 690)

    y = 660
    num = 1

    for q in questions:

        pdf.drawString(
            60,
            y,
            str(num) + ". " + q[0]
        )

        y = y - 30
        num = num + 1

    pdf.line(50, y-20, 250, y-20)
    pdf.drawString(50, y-40, "Teacher Signature")

    pdf.save()

    return "Professional PDF Created"
    
@app.route('/delete/<int:id>')
def delete_question(id):

    conn = sqlite3.connect('exam.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM questions WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_questions')
    
@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')
    
@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit_question(id):

    conn = sqlite3.connect('exam.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        subject = request.form['subject']
        unit = request.form['unit']
        difficulty = request.form['difficulty']
        question = request.form['question']

        cursor.execute(
            "UPDATE questions SET subject=?, unit=?, difficulty=?, question=? WHERE id=?",
            (subject, unit, difficulty, question, id)
        )

        conn.commit()
        conn.close()

        return redirect('/view_questions')

    cursor.execute(
        "SELECT * FROM questions WHERE id=?",
        (id,)
    )

    data = cursor.fetchone()
    conn.close()

    return render_template(
        'edit_question.html',
        question=data
    )
    
@app.route('/upload_syllabus', methods=['GET','POST'])
def upload_syllabus():

    if request.method == 'POST':

        file = request.files['syllabus']
        difficulty = request.form['difficulty']

        text = file.read().decode('utf-8')
        topics = text.splitlines()

        conn = sqlite3.connect('exam.db')
        cursor = conn.cursor()

        questions = []

        for topic in topics:

            if difficulty == "Mix":

                for level in ['Easy', 'Medium', 'Hard']:

                    cursor.execute(
                        "SELECT question FROM questions WHERE question LIKE ? AND difficulty=? ORDER BY RANDOM() LIMIT 1",
                        ('%' + topic + '%', level)
                    )

                    data = cursor.fetchall()

                    if data:
                        questions.extend(data)

            else:

                cursor.execute(
                    "SELECT question FROM questions WHERE question LIKE ? AND difficulty=? ORDER BY RANDOM() LIMIT 1",
                    ('%' + topic + '%', difficulty)
                )

                data = cursor.fetchall()

                if data:
                    questions.extend(data)

        conn.close()

        return render_template(
            'paper.html',
            questions=questions,
            subject="Syllabus Based Paper"
        )

    return render_template('upload_syllabus.html')
if __name__ == '__main__':
    app.secret_key = "abc123"
    app.run(debug=True)