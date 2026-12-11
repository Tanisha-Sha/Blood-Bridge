import os
import subprocess
import threading
from flask import Flask, request, render_template_string

app = Flask(__name__)
BINARY_PATH = "./blood_donor_app"
db_lock = threading.Lock()


def run_cpp(lines: list[str]) -> str:
    if not os.path.exists(BINARY_PATH):
        return "Error: './blood_donor_app' binary was not found."

    # Append blank lines + "8" so any "Press Enter" pause and the main menu exit cleanly
    payload = "\n".join(lines + ["", "8", ""]) + "\n"
    with db_lock:
        try:
            proc = subprocess.run(
                [BINARY_PATH],
                input=payload,
                text=True,
                capture_output=True,
                timeout=5,
            )
            out = proc.stdout.strip()
            if proc.stderr.strip():
                out += f"\n[stderr]\n{proc.stderr.strip()}"
            return out or "(No output returned)"
        except subprocess.TimeoutExpired as exc:
            partial = (exc.stdout or "").strip()
            return (
                "Program paused waiting for another input line.\n"
                "--- Output captured before pause ---\n"
                f"{partial}"
            )
        except Exception as exc:
            return f"Error running program: {exc}"


PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Blood Donor Finder</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #f6f8fa; color: #1f2328; margin: 0; padding: 20px; }
    .wrap { max-width: 1050px; margin: 0 auto; }
    h1 { margin: 0 0 4px; color: #b91c1c; }
    .top-bar { display: flex; gap: 10px; margin: 16px 0; }
    .top-bar form { flex: 1; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; }
    .card { background: #fff; border: 1px solid #d0d7de; border-radius: 10px; padding: 16px; }
    .card h2 { margin: 0 0 10px; font-size: 1.05rem; }
    label { display: block; font-size: 0.85rem; font-weight: 600; margin-top: 8px; }
    input, select { width: 100%; padding: 8px; margin-top: 4px; border: 1px solid #d0d7de; border-radius: 6px; box-sizing: border-box; }
    button { margin-top: 12px; width: 100%; padding: 9px; border: none; border-radius: 6px; background: #b91c1c; color: #fff; font-weight: 600; cursor: pointer; }
    button.dark { background: #24292f; }
    .console { margin-top: 20px; background: #0d1117; color: #e6edf3; padding: 16px; border-radius: 10px; font-family: monospace; white-space: pre-wrap; }
  </style>
</head>
<body>
  <div class="wrap">
    <h1>Blood Donor Finder</h1>
    <div>Live Web Interface over C++ &amp; SQLite</div>

    <div class="top-bar">
      <form method="POST">
        <input type="hidden" name="action" value="view_donors" />
        <button type="submit" class="dark">View All Donors (2)</button>
      </form>
      <form method="POST">
        <input type="hidden" name="action" value="view_requests" />
        <button type="submit" class="dark">View Blood Requests (7)</button>
      </form>
    </div>

    <div class="grid">
      <div class="card">
        <h2>1. Add New Donor</h2>
        <form method="POST">
          <input type="hidden" name="action" value="add_donor" />
          <label>Name</label><input name="name" required />
          <label>Age</label><input name="age" type="number" required />
          <label>Blood Group</label>
          <select name="blood_group">
            <option>A+</option><option>A-</option><option>B+</option><option>B-</option>
            <option>O+</option><option>O-</option><option>AB+</option><option>AB-</option>
          </select>
          <label>City</label><input name="city" required />
          <label>Contact</label><input name="contact" required />
          <button type="submit">Add Donor</button>
        </form>
      </div>

      <div class="card">
        <h2>3. Search Donors</h2>
        <form method="POST">
          <input type="hidden" name="action" value="search_donors" />
          <label>Blood Group</label>
          <select name="blood_group">
            <option>A+</option><option>A-</option><option>B+</option><option>B-</option>
            <option>O+</option><option>O-</option><option>AB+</option><option>AB-</option>
          </select>
          <label>City</label><input name="city" required />
          <button type="submit">Search Donors</button>
        </form>
      </div>

      <div class="card">
        <h2>4. Update Donor Details</h2>
        <form method="POST">
          <input type="hidden" name="action" value="update_donor" />
          <label>Donor ID</label><input name="id" type="number" required />
          <label>Name</label><input name="name" required />
          <label>Age</label><input name="age" type="number" required />
          <label>Blood Group</label>
          <select name="blood_group">
            <option>A+</option><option>A-</option><option>B+</option><option>B-</option>
            <option>O+</option><option>O-</option><option>AB+</option><option>AB-</option>
          </select>
          <label>City</label><input name="city" required />
          <label>Contact</label><input name="contact" required />
          <button type="submit">Update Donor</button>
        </form>
      </div>

      <div class="card">
        <h2>5. Delete Donor</h2>
        <form method="POST">
          <input type="hidden" name="action" value="delete_donor" />
          <label>Donor ID</label><input name="id" type="number" required />
          <button type="submit">Delete Donor</button>
        </form>
      </div>

      <div class="card">
        <h2>6. Register Blood Request</h2>
        <form method="POST">
          <input type="hidden" name="action" value="add_request" />
          <label>Blood Group</label>
          <select name="blood_group">
            <option>A+</option><option>A-</option><option>B+</option><option>B-</option>
            <option>O+</option><option>O-</option><option>AB+</option><option>AB-</option>
          </select>
          <label>City</label><input name="city" required />
          <label>Contact / Details</label><input name="contact" required />
          <button type="submit">Register Request</button>
        </form>
      </div>
    </div>

    <div class="console">{{ output }}</div>
  </div>
</body>
</html>
"""



@app.route("/", methods=["GET", "POST"])
def home():
    output = "Ready. Click a button above to run a C++ action."
    if request.method == "POST":
        action = request.form.get("action", "view_donors")
        if action == "add_donor":
            lines = [
                "1",
                request.form["name"].strip(),
                request.form["age"].strip(),
                request.form["blood_group"].strip(),
                request.form["city"].strip(),
                request.form["contact"].strip(),
            ]
        elif action == "search_donors":
            lines = [
                "3",
                request.form["blood_group"].strip(),
                request.form["city"].strip(),
            ]
        elif action == "update_donor":
            lines = [
                "4",
                request.form["id"].strip(),
                request.form["name"].strip(),
                request.form["age"].strip(),
                request.form["blood_group"].strip(),
                request.form["city"].strip(),
                request.form["contact"].strip(),
            ]
        elif action == "delete_donor":
            lines = [
                "5",
                request.form["id"].strip(),
                "Y",
            ]
        elif action == "add_request":
            lines = [
                "6",
                request.form["blood_group"].strip(),
                request.form["city"].strip(),
                request.form["contact"].strip(),
            ]
        elif action == "view_requests":
            lines = ["7"]
        else:
            lines = ["2"]

        output = run_cpp(lines)

    return render_template_string(PAGE, output=output)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
