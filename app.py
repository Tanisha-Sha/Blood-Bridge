import os
import re
import subprocess
import threading
from datetime import date
from flask import Flask, request, render_template_string

app = Flask(__name__)
BINARY_PATH = "./blood_donor_app"
db_lock = threading.Lock()


def clean_output(raw: str, action: str = "view_donors") -> str:
    """Return clean status messages for write/delete actions, or full records for view/search."""
    lines = raw.splitlines()
    filtered = []
    skip_menu = False

    for line in lines:
        stripped = line.strip()
        if "BLOOD DONOR FINDER" in line:
            skip_menu = True
            if filtered and set(filtered[-1].strip()) == {"="}:
                filtered.pop()
            continue
        if skip_menu:
            if line.startswith("Enter your choice (1-8):"):
                skip_menu = False
            continue
        if stripped in (
            "Thank you for using Blood Donor Finder!",
            "Exiting application...",
            "Database connected successfully!",
        ):
            continue

        # Break concatenated piped prompts onto separate lines
        line = re.sub(r":\s+(?=[A-Z])", ":\n", line)
        filtered.append(line)

    # For actions that modify/delete records, show only status/confirmation/error lines
    if action in ("add_donor", "update_donor", "delete_donor", "add_request"):
        status_lines = []
        for item in filtered:
            for sub in item.splitlines():
                s = sub.strip()
                if not s:
                    continue
                low = s.lower()
                if (
                    s.startswith("---")
                    or s.startswith("Enter ")
                    or s.endswith(":")
                    or "(y/n)" in low
                    or low.startswith(("id:", "name:", "age:", "gender:", "blood group:", "phone:", "city:", "last donation"))
                ):
                    continue
                if any(
                    k in low
                    for k in (
                        "added",
                        "updated",
                        "deleted",
                        "registered",
                        "success",
                        "error",
                        "invalid",
                        "not found",
                        "failed",
                        "cancelled",
                        "[!]",
                    )
                ):
                    status_lines.append(s)
        if status_lines:
            return "\n".join(dict.fromkeys(status_lines))
        if action == "delete_donor":
            return "Donor deleted."

    cleaned = "\n".join(filtered).strip()
    return cleaned or raw.strip() or "(No output returned)"
   

def run_cpp(lines: list[str],action:str="view_donors") -> str:
    if not os.path.exists(BINARY_PATH):
        return "Error: './blood_donor_app' binary was not found."

    # Send the exact menu choice + inputs, followed by 8 to exit cleanly
    payload = "\n".join(lines + ["8"]) + "\n"
    with db_lock:
        try:
            proc = subprocess.run(
                [BINARY_PATH],
                input=payload,
                text=True,
                capture_output=True,
                timeout=8,
            )
            combined = proc.stdout
            if proc.stderr.strip():
                combined += f"\n[stderr]\n{proc.stderr.strip()}"
            return clean_output(combined,action)
        except subprocess.TimeoutExpired as exc:
            partial = (exc.stdout or "").strip()
            return (
                "Input validation rejected one of the fields (check phone/date/name format).\n"
                "--- Output captured ---\n"
                f"{clean_output(partial,action)}"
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
    body { font-family: system-ui, -apple-system, sans-serif; background: #f6f8fa; color: #1f2328; margin: 0; padding: 20px; }
    .wrap { max-width: 1120px; margin: 0 auto; }
    header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 14px; }
    h1 { margin: 0; color: #b91c1c; font-size: 1.65rem; }
    .sub { color: #57606a; font-size: 0.9rem; }
    .top-bar { display: flex; gap: 10px; margin: 14px 0; }
    .top-bar form { flex: 1; }
    .console { margin: 14px 0 20px; background: #0d1117; color: #e6edf3; padding: 16px; border-radius: 10px; font-family: ui-monospace, Consolas, monospace; font-size: 0.9rem; line-height: 1.45; white-space: pre-wrap; border: 1px solid #30363d; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(310px, 1fr)); gap: 16px; }
    .card { background: #fff; border: 1px solid #d0d7de; border-radius: 10px; padding: 16px; box-shadow: 0 1px 2px rgba(0,0,0,0.04); }
    .card h2 { margin: 0 0 10px; font-size: 1.05rem; color: #111827; border-bottom: 1px solid #eaeef2; padding-bottom: 8px; }
    label { display: block; font-size: 0.82rem; font-weight: 600; margin-top: 8px; color: #374151; }
    input, select { width: 100%; padding: 8px; margin-top: 3px; border: 1px solid #d0d7de; border-radius: 6px; box-sizing: border-box; font-size: 0.9rem; }
    button { margin-top: 12px; width: 100%; padding: 9px 12px; border: none; border-radius: 6px; background: #b91c1c; color: #fff; font-weight: 600; cursor: pointer; font-size: 0.92rem; }
    button:hover { background: #991b1b; }
    button.dark { background: #24292f; margin-top: 0; }
    button.dark:hover { background: #1b1f23; }
    .hint { font-size: 0.76rem; color: #6e7781; margin-top: 2px; }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>Blood Donor Finder</h1>
        <div class="sub">C++17 &amp; SQLite Console Engine — Live Web Interface</div>
      </div>
    </header>

    <div class="top-bar">
      <form method="POST">
        <input type="hidden" name="action" value="view_donors" />
        <button type="submit" class="dark">View All Donors </button>
      </form>
      <form method="POST">
        <input type="hidden" name="action" value="view_requests" />
        <button type="submit" class="dark">View Blood Requests </button>
      </form>
    </div>

    <div class="console">{{ output }}</div>

    <div class="grid">
      <div class="card">
        <h2>1. Add New Donor</h2>
        <form method="POST">
          <input type="hidden" name="action" value="add_donor" />
          <label>Donor Name</label>
          <input name="name" placeholder="e.g. Aarav Sharma" pattern="[A-Za-z][A-Za-z .'-]*" required />
          <label>Age (18–65)</label>
          <input name="age" type="number" min="18" max="65" placeholder="25" required />
          <label>Gender</label>
          <select name="gender">
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="Other">Other</option>
          </select>
          <label>Blood Group</label>
          <select name="blood_group">
            <option>A+</option><option>A-</option><option>B+</option><option>B-</option>
            <option>O+</option><option>O-</option><option>AB+</option><option>AB-</option>
          </select>
          <label>10-Digit Contact Number</label>
          <input name="phone" placeholder="9876543210" pattern="[6-9][0-9]{9}" maxlength="10" required />
          <div class="hint">Must be 10 digits starting with 6, 7, 8, or 9</div>
          <label>City</label>
          <input name="city" placeholder="e.g. Ujjain" pattern="[A-Za-z][A-Za-z .'-]*" required />
          <label>Last Donation Date (DD-MM-YYYY)</label>
          <input name="last_donation_date" value="{{ today }}" pattern="[0-9]{2}-[0-9]{2}-[0-9]{4}" required />
          <button type="submit">Add Donor</button>
        </form>
      </div>

      <div class="card">
        <h2>3. Search Active Donors</h2>
        <form method="POST">
          <input type="hidden" name="action" value="search_donors" />
          <label>Blood Group</label>
          <select name="blood_group">
            <option>A+</option><option>A-</option><option>B+</option><option>B-</option>
            <option>O+</option><option>O-</option><option>AB+</option><option>AB-</option>
          </select>
          <label>City</label>
          <input name="city" placeholder="e.g. Ujjain" pattern="[A-Za-z][A-Za-z .'-]*" required />
          <button type="submit">Search Donors</button>
        </form>
      </div>

      <div class="card">
        <h2>4. Update Donor Details</h2>
        <form method="POST">
          <input type="hidden" name="action" value="update_donor" />
          <label>Donor ID</label>
          <input name="id" type="number" min="1" placeholder="1" required />
          <label>Donor Name</label>
          <input name="name" placeholder="e.g. Aarav Sharma" pattern="[A-Za-z][A-Za-z .'-]*" required />
          <label>Age (18–65)</label>
          <input name="age" type="number" min="18" max="65" placeholder="26" required />
          <label>Gender</label>
          <select name="gender">
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="Other">Other</option>
          </select>
          <label>Blood Group</label>
          <select name="blood_group">
            <option>A+</option><option>A-</option><option>B+</option><option>B-</option>
            <option>O+</option><option>O-</option><option>AB+</option><option>AB-</option>
          </select>
          <label>10-Digit Contact Number</label>
          <input name="phone" placeholder="9876543210" pattern="[6-9][0-9]{9}" maxlength="10" required />
          <label>City</label>
          <input name="city" placeholder="e.g. Ujjain" pattern="[A-Za-z][A-Za-z .'-]*" required />
          <label>Last Donation Date (DD-MM-YYYY)</label>
          <input name="last_donation_date" value="{{ today }}" pattern="[0-9]{2}-[0-9]{2}-[0-9]{4}" required />
          <button type="submit">Update Donor</button>
        </form>
      </div>

      <div class="card">
        <h2>5. Delete Donor</h2>
        <form method="POST">
          <input type="hidden" name="action" value="delete_donor" />
          <label>Donor ID</label>
          <input name="id" type="number" min="1" placeholder="1" required />
          <button type="submit">Delete Donor</button>
        </form>
      </div>

      <div class="card">
        <h2>6. Register Blood Request</h2>
        <form method="POST">
          <input type="hidden" name="action" value="add_request" />
          <label>Patient Name</label>
          <input name="patient_name" placeholder="e.g. Rohan Verma" pattern="[A-Za-z][A-Za-z .'-]*" required />
          <label>Required Blood Group</label>
          <select name="blood_group">
            <option>A+</option><option>A-</option><option>B+</option><option>B-</option>
            <option>O+</option><option>O-</option><option>AB+</option><option>AB-</option>
          </select>
          <label>Units Required (1–100)</label>
          <input name="units" type="number" min="1" max="100" value="2" required />
          <label>Hospital Name</label>
          <input name="hospital_name" placeholder="e.g. City Care Hospital" required />
          <label>City</label>
          <input name="city" placeholder="e.g. Ujjain" pattern="[A-Za-z][A-Za-z .'-]*" required />
          <label>10-Digit Contact Number</label>
          <input name="contact" placeholder="9876543210" pattern="[6-9][0-9]{9}" maxlength="10" required />
          <label>Request Date (DD-MM-YYYY)</label>
          <input name="request_date" value="{{ today }}" pattern="[0-9]{2}-[0-9]{2}-[0-9]{4}" required />
          <button type="submit">Register Request</button>
        </form>
      </div>
    </div>
  </div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    today_str = date.today().strftime("%d-%m-%Y")
    action="view_donors"
    if request.method == "POST":
        action = request.form.get("action", "view_donors")
        if action == "add_donor":
            # Exact order in donor.cpp: name, age, gender, bloodGroup, phone, city, lastDonationDate
            lines = [
                "1",
                request.form["name"].strip(),
                request.form["age"].strip(),
                request.form["gender"].strip(),
                request.form["blood_group"].strip(),
                request.form["phone"].strip(),
                request.form["city"].strip(),
                request.form["last_donation_date"].strip(),
            ]
        elif action == "search_donors":
            # Exact order in database.cpp: bloodGroup, city
            lines = [
                "3",
                request.form["blood_group"].strip(),
                request.form["city"].strip(),
            ]
        elif action == "update_donor":
            # Exact order in database.cpp + donor.cpp: id, name, age, gender, bloodGroup, phone, city, lastDonationDate
            lines = [
                "4",
                request.form["id"].strip(),
                request.form["name"].strip(),
                request.form["age"].strip(),
                request.form["gender"].strip(),
                request.form["blood_group"].strip(),
                request.form["phone"].strip(),
                request.form["city"].strip(),
                request.form["last_donation_date"].strip(),
            ]
        elif action == "delete_donor":
            # Exact order in main.cpp: id, Y
            lines = [
                "5",
                request.form["id"].strip(),
                "Y",
            ]
        elif action == "add_request":
            # Exact order in request.cpp: patientName, bloodGroup, unitsRequired, hospitalName, city, contact, requestDate
            lines = [
                "6",
                request.form["patient_name"].strip(),
                request.form["blood_group"].strip(),
                request.form["units"].strip(),
                request.form["hospital_name"].strip(),
                request.form["city"].strip(),
                request.form["contact"].strip(),
                request.form["request_date"].strip(),
            ]
        elif action == "view_requests":
            lines = ["7"]
        else:
            lines = ["2"]
    else:
        lines = ["2"]

    output = run_cpp(lines,action)
    return render_template_string(PAGE, output=output, today=today_str)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

