
import os
import re
import json
from pathlib import Path
from flask import Flask, render_template_string, request, redirect, url_for, jsonify

app = Flask(__name__)

# Read configuration from environment variables
DATA_DIR = os.environ.get("DATA_DIR", "data")
PORT = int(os.environ.get("PORT", 5000))

app.config["DATA_DIR"] = DATA_DIR

HTML_TEMPLATE = '''
<!doctype html>
<title>Assignment Submission Portal</title>
<div style="font-family: Arial; width: 500px; margin: auto; padding: 20px;">
  <h2>Assignment Submission Portal</h2>
  <form method="post">
    Name: <input type="text" name="name" required><br><br>
    Reg No: <input type="text" name="reg_no" required><br><br>
    Assignment Title: <input type="text" name="title" required><br><br>
    Submission URL: <input type="url" name="url" required><br><br>
    <input type="submit" value="Submit">
  </form>
  {% if error %}
    <p style="color: red;">{{ error }}</p>
  {% endif %}
  <h3>Submissions List</h3>
  <ul>
    {% for sub in submissions %}
      <li>{{ sub.name }} ({{ sub.reg_no }}) - {{ sub.title }}:
      <a href="{{ sub.url }}" target="_blank">{{ sub.url }}</a></li>
    {% endfor %}
  </ul>
</div>
'''


# Get the JSON storage file
def get_storage_file():
    data_dir = Path(app.config["DATA_DIR"])
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "submissions.json"


# Load submissions from JSON file
def load_submissions():
    storage_file = get_storage_file()

    if not storage_file.exists():
        return []

    with open(storage_file, "r", encoding="utf-8") as file:
        return json.load(file)


# Save submissions to JSON file
def save_submissions(submissions):
    storage_file = get_storage_file()

    with open(storage_file, "w", encoding="utf-8") as file:
        json.dump(submissions, file, indent=4)


@app.route("/", methods=["GET", "POST"])
def index():
    error = None

    if request.method == "POST":
        name = request.form.get("name", "")
        reg_no = request.form.get("reg_no", "")
        title = request.form.get("title", "")
        url = request.form.get("url", "")

        url_pattern = re.compile(
            r'^(https?://)?[\w-]+(\.[\w-]+)+[/#?]?.*$'
        )

        if not reg_no:
            error = "Missing registration number"
        elif not url or not url_pattern.match(url):
            error = "Invalid submission URL"
        else:
            submissions = load_submissions()
            submissions.append({
                "name": name,
                "reg_no": reg_no,
                "title": title,
                "url": url
            })
            save_submissions(submissions)

            return redirect(url_for("index"))

    return render_template_string(
        HTML_TEMPLATE,
        submissions=load_submissions(),
        error=error
    )


@app.route("/api/submit", methods=["POST"])
def api_submit():
    data = request.get_json(silent=True)

    if not data or not data.get("reg_no"):
        return jsonify({
            "status": "rejected",
            "message": "Missing registration number"
        }), 400

    url = data.get("url", "")

    if not url.startswith("http://") and not url.startswith("https://"):
        return jsonify({
            "status": "rejected",
            "message": "Invalid submission URL"
        }), 400

    submissions = load_submissions()
    submissions.append(data)
    save_submissions(submissions)

    return jsonify({
        "status": "saved",
        "message": "The submission is saved and appears in the submission list."
    }), 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=PORT,
        debug=False
    )
