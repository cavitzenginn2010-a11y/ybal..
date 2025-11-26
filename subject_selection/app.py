from flask import Flask, render_template_string, request, redirect, session

app = Flask(__name__)
app.secret_key = "supersecret"

# Subjects with max 4 students each
subjects = {
    "Matematik": [],
    "İngilizce": [],
    "Kimya": [],
    "Edebiyat": [],
    "Biyoloji": [],
    "Tarih": [],
    "Din Kültürü": []
}
MAX_PER_SUBJECT = 4
MAX_PER_STUDENT = 1

# HTML template
TEMPLATE = '''
<h2>Welcome, {{ student }}</h2>
<h3>Select a subject:</h3>
<form method="post">
{% for sub, students in subjects.items() %}
    {% set remaining = MAX_PER_SUBJECT - students|length %}
    {% if remaining > 0 %}
        <button type="submit" name="subject" value="{{ sub }}">{{ sub }} ({{ remaining }} spots left)</button><br><br>
    {% else %}
        <button disabled style="background:red;color:white">{{ sub }} CLOSED</button><br><br>
    {% endif %}
{% endfor %}
</form>

<h3>Your selections: {{ selected if selected else "None" }}</h3>
'''

# Login page
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        student = request.form.get("student").strip()
        if student:
            session['student'] = student
            return redirect("/select")
    return '''
    <h2>Student Login</h2>
    <form method="post">
        <input type="text" name="student" placeholder="Enter your name" required>
        <input type="submit" value="Login">
    </form>
    '''

# Subject selection page
@app.route("/select", methods=["GET", "POST"])
def select_subject():
    student = session.get('student')
    if not student:
        return redirect("/")

    if request.method == "POST":
        choice = request.form.get("subject")
        picked = [sub for sub, students in subjects.items() if student in students]

        if choice:
            if student in subjects[choice]:
                return f"<h3>You already selected {choice}!</h3><a href='/select'>Go back</a>"
            if len(subjects[choice]) >= MAX_PER_SUBJECT:
                return f"<h3>{choice} is full!</h3><a href='/select'>Go back</a>"
            if len(picked) >= MAX_PER_STUDENT:
                return f"<h3>You already selected {MAX_PER_STUDENT} subjects!</h3><a href='/select'>Go back</a>"
            subjects[choice].append(student)
            return redirect("/select")

    picked = [sub for sub, students in subjects.items() if student in students]
    return render_template_string(TEMPLATE, student=student, subjects=subjects, MAX_PER_SUBJECT=MAX_PER_SUBJECT, selected=", ".join(picked))

# Teacher results page
@app.route("/results")
def results():
    html = "<h2>All Subject Selections</h2>"
    for sub, students in subjects.items():
        html += f"<b>{sub}:</b> {', '.join(students) if students else 'None'}<br>"
    return html

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))  # Use Render's port or default 5000 locally
    app.run(host="0.0.0.0", port=port)