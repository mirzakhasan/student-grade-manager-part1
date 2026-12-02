from flask import Flask, redirect, render_template_string, request, url_for

app = Flask(__name__)

students = []
next_id = 1


def calculate_average(student_list):
    if not student_list:
        return 0
    return round(sum(s["grade"] for s in student_list) / len(student_list), 2)


def get_top_student(student_list):
    if not student_list:
        return "N/A"
    top = max(student_list, key=lambda s: s["grade"])
    return f"{top['name']} ({top['grade']})"


def count_students(student_list):
    return len(student_list)


HTML_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Student Grade Manager</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 16px; }
    .stats { display: flex; gap: 16px; margin: 20px 0; flex-wrap: wrap; }
    .card { border: 1px solid #ddd; border-radius: 8px; padding: 12px 16px; }
    table { width: 100%; border-collapse: collapse; }
    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
    .error { color: #b00020; margin: 12px 0; }
  </style>
</head>
<body>
  <h1>Student Grade Manager</h1>
  {% if error %}<p class="error">{{ error }}</p>{% endif %}
  <form method="post" action="/">
    <input type="text" name="name" placeholder="Student name">
    <input type="text" name="grade" placeholder="Grade (0-100)">
    <button type="submit">Add Student</button>
  </form>

  <div class="stats">
    <div class="card"><strong>Registered Students:</strong> {{ total }}</div>
    <div class="card"><strong>Average Grade:</strong> {{ average }}</div>
    <div class="card"><strong>Highest Grade:</strong> {{ highest }}</div>
  </div>

  <table>
    <thead>
      <tr><th>ID</th><th>Name</th><th>Grade</th><th>Action</th></tr>
    </thead>
    <tbody>
      {% for s in students %}
      <tr>
        <td>{{ s.id }}</td>
        <td>{{ s.name }}</td>
        <td>{{ s.grade }}</td>
        <td>
          <form method="post" action="/delete/{{ s.id }}" style="display:inline;">
            <button type="submit">Delete</button>
          </form>
        </td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    global next_id
    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        raw_grade = request.form.get("grade", "").strip()
        if not name:
            error = "Student name cannot be empty."
        else:
            try:
                grade = int(raw_grade)
                if grade < 0 or grade > 100:
                    error = "Grade must be between 0 and 100."
                else:
                    students.append({"id": next_id, "name": name, "grade": grade})
                    next_id += 1
                    return redirect(url_for("index"))
            except ValueError:
                error = "Grade must be a valid integer."

    return render_template_string(
        HTML_TEMPLATE,
        students=students,
        total=count_students(students),
        average=calculate_average(students),
        highest=get_top_student(students),
        error=error,
    )


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    global students
    students = [s for s in students if s["id"] != student_id]
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)