# server.py
import http.server
import socketserver
import json
import subprocess
import sys
import os
import csv
from urllib.parse import urlparse, parse_qs
from pathlib import Path
import time
import datetime

ROOT = Path(__file__).parent.resolve()
UPLOAD_DIR = ROOT / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
HISTORY_FILE = ROOT / "attendance_history.csv"
LEAVE_FILE = ROOT / "leaverequests.json"

PORT = 8000

# Mock User Database
USERS = {
    "madhu": {"password": "123", "role": "staff", "name": "Madhu"},
    "ashika": {"password": "123", "role": "student", "name": "Ashika"},
    "neve": {"password": "123", "role": "student", "name": "Neve"},
    "mathi": {"password": "123", "role": "student", "name": "Mathi"},
    "afrin": {"password": "123", "role": "student", "name": "Afrin"},
    "student1": {"password": "123", "role": "student", "name": "Student 1"},
}

def read_request_body(handler):
    length = int(handler.headers.get("Content-Length", 0))
    return handler.rfile.read(length)

def ensure_leave_file():
    if not LEAVE_FILE.exists():
        LEAVE_FILE.write_text("[]", encoding="utf-8")

class Handler(http.server.SimpleHTTPRequestHandler):

    def translate_path(self, path):
        # serve files from the project root
        path = path.lstrip("/")
        full = ROOT / path
        return str(full)

    # ----- POST handlers -----
    def do_POST(self):
        p = urlparse(self.path).path

        # ---- login ----
        if p == "/api/login":
            body = read_request_body(self)
            try:
                data = json.loads(body.decode())
            except:
                return self.respond({"success": False, "error": "bad json"})
            username = data.get("username", "").lower()
            password = data.get("password")
            
            user = USERS.get(username)
            if user and user["password"] == password:
                return self.respond({
                    "success": True, 
                    "role": user["role"],
                    "name": user["name"],
                    "username": username
                })
            else:
                return self.respond({"success": False, "error": "invalid credentials"})

        # ---- upload (multipart) ----
        if p == "/api/upload":
            content_type = self.headers.get("Content-Type", "")
            if "multipart/form-data" not in content_type:
                return self.respond({"success": False, "error": "expected multipart/form-data"})
            try:
                # parse boundary
                boundary = content_type.split("boundary=")[1].encode()
                body = read_request_body(self)
                parts = body.split(b"--" + boundary)
                for part in parts:
                    if b'Content-Disposition' in part and b'filename=' in part:
                        # file content after double CRLF
                        file_start = part.split(b"\r\n\r\n", 1)[1]
                        # The part ends with \r\n before the boundary. 
                        # We must strictly remove the last 2 bytes (\r\n).
                        if file_start.endswith(b"\r\n"):
                            file_data = file_start[:-2]
                        else:
                            file_data = file_start
                            
                        fname = "upload.jpg"
                        with open(UPLOAD_DIR / fname, "wb") as f:
                            f.write(file_data)
                        return self.respond({"success": True, "path": str(UPLOAD_DIR / fname)})
                return self.respond({"success": False, "error": "no file part found"})
            except Exception as e:
                return self.respond({"success": False, "error": str(e)})

        # ---- save attendance (legacy) ----
        if p == "/api/save-attendance":
            body = read_request_body(self)
            data = json.loads(body.decode() or "{}")
            rows = data.get("rows")
            ts = data.get("time") # format expected: YYYY-MM-DD HH:MM
            if not rows:
                return self.respond({"success": False, "error": "no rows"})
            new_file = not HISTORY_FILE.exists()
            with open(HISTORY_FILE, "a", newline="") as f:
                writer = csv.writer(f)
                if new_file:
                    writer.writerow(["Time", "Date", "Name", "Status"]) # Added Date column
                
                # Try to parse date from time string if possible, or use current date
                date_str = time.strftime("%Y-%m-%d")
                
                for r in rows:
                    writer.writerow([ts, date_str, r.get("name"), r.get("status")])
            return self.respond({"success": True})

        # ---- create leave request ----
        if p == "/api/leave":
            body = read_request_body(self)
            data = json.loads(body.decode() or "{}")
            
            # Fields: name (student name), type, start_date, days, reason
            ensure_leave_file()
            arr = json.loads(LEAVE_FILE.read_text(encoding="utf-8"))
            req = {
                "id": int(time.time() * 1000),
                "name": data.get("name"),
                "student_username": data.get("student_username"), # to link back to user
                "type": data.get("type", "Other"),
                "date": data.get("date"), # start date
                "days": data.get("days"),
                "reason": data.get("reason", ""),
                "status": "Pending",
                "created": time.strftime("%Y-%m-%d %H:%M:%S")
            }
            arr.append(req)
            LEAVE_FILE.write_text(json.dumps(arr, indent=2), encoding="utf-8")
            return self.respond({"success": True, "request": req})

        # unknown
        return self.respond({"success": False, "error": "unknown POST path"})

    # ----- PUT handlers (used for updates) -----
    def do_PUT(self):
        p = urlparse(self.path).path
        
        # ---- update leave status ----
        # Expected path: /api/leave/<id>
        if p.startswith("/api/leave/"):
            try:
                req_id = int(p.split("/")[-1])
            except ValueError:
                return self.respond({"success": False, "error": "invalid id"})
            
            body = read_request_body(self)
            data = json.loads(body.decode() or "{}")
            status = data.get("status")
            
            if status not in ["Approved", "Rejected"]:
                 return self.respond({"success": False, "error": "invalid status"})

            ensure_leave_file()
            arr = json.loads(LEAVE_FILE.read_text(encoding="utf-8"))
            found = False
            approved_req = None
            for r in arr:
                if r.get("id") == req_id:
                    r["status"] = status
                    r["actionDate"] = time.strftime("%Y-%m-%d")
                    found = True
                    approved_req = r
                    break
            
            if found:
                LEAVE_FILE.write_text(json.dumps(arr, indent=2), encoding="utf-8")
                
                # When approved, mark attendance as Leave for each leave day
                if status == "Approved" and approved_req:
                    try:
                        student_name = approved_req.get("name", "")
                        start_date_str = approved_req.get("date", "")
                        num_days = int(approved_req.get("days", 1))
                        start_date = datetime.date.fromisoformat(start_date_str)
                        
                        # Build set of leave dates
                        leave_dates = set()
                        for day_offset in range(num_days):
                            leave_date = start_date + datetime.timedelta(days=day_offset)
                            leave_dates.add(leave_date.strftime("%Y-%m-%d"))
                        
                        # Read existing CSV and update in-place
                        rows_data = []
                        has_header = False
                        dates_covered = set()
                        
                        if HISTORY_FILE.exists():
                            with open(HISTORY_FILE, "r", newline="") as f:
                                reader = csv.DictReader(f)
                                has_header = True
                                for row in reader:
                                    if row.get("Name") == student_name and row.get("Date") in leave_dates:
                                        row["Status"] = "Leave"
                                        dates_covered.add(row["Date"])
                                    rows_data.append(row)
                        
                        # Write back updated rows
                        with open(HISTORY_FILE, "w", newline="") as f:
                            writer = csv.writer(f)
                            writer.writerow(["Time", "Date", "Name", "Status"])
                            for row in rows_data:
                                writer.writerow([row.get("Time",""), row.get("Date",""), row.get("Name",""), row.get("Status","")])
                            
                            # Add rows for any leave dates not already in history
                            for ld in sorted(leave_dates - dates_covered):
                                writer.writerow(["09:00 AM", ld, student_name, "Leave"])
                        
                        print(f"Leave marked for {student_name} on dates: {sorted(leave_dates)}")
                    except Exception as e:
                        print(f"Warning: could not update attendance for leave: {e}")
                
                return self.respond({"success": True})
            else:
                return self.respond({"success": False, "error": "request not found"})
                
        return self.respond({"success": False, "error": "unknown PUT path"})


    # ----- GET handlers -----
    def do_GET(self):
        p = urlparse(self.path).path
        query = parse_qs(urlparse(self.path).query)

        # start recognition: runs recognize.py on latest uploaded image
        if p == "/api/start-recognition":
            img = UPLOAD_DIR / "upload.jpg"
            if not img.exists():
                return self.respond({"success": False, "error": "no uploaded image"})
            try:
                # Run recognition script
                print(f"Running recognition on: {img}")
                result = subprocess.run([sys.executable, "recognize.py", str(img)], capture_output=True, text=True, cwd=str(ROOT), timeout=60)
                print("STDOUT:", result.stdout)
                print("STDERR:", result.stderr)
                
                try:
                    data = json.loads(result.stdout)
                except json.JSONDecodeError:
                    # If JSON fails, return stdout/stderr to help debug
                    data = {
                        "success": False, 
                        "error": "Recognition script failed", 
                        "stdout": result.stdout,
                        "stderr": result.stderr
                    }
                
                return self.respond(data)
            except Exception as e:
                return self.respond({"success": False, "error": str(e)})

        # get attendance history
        if p == "/api/history":
            rows = []
            if HISTORY_FILE.exists():
                with open(HISTORY_FILE, "r") as f:
                    reader = csv.DictReader(f)
                    for r in reader:
                        rows.append(r)
            
            # Filter by student if requested
            student_name = query.get("student", [None])[0]
            if student_name:
                # Case-insensitive partial match for convenience
                rows = [r for r in rows if student_name.lower() in r.get("Name", "").lower()]

            return self.respond({"success": True, "history": rows})

         # get all leave requests (or filter by student)
        if p == "/api/leave":
            ensure_leave_file()
            arr = json.loads(LEAVE_FILE.read_text(encoding="utf-8"))
            
            student_user = query.get("student_username", [None])[0]
            if student_user:
                arr = [r for r in arr if r.get("student_username") == student_user]
                
            return self.respond({"success": True, "requests": arr})

        # get list of students (from labels.json)
        if p == "/api/students":
            if os.path.exists("labels.json"):
                try:
                    labels = json.loads(Path("labels.json").read_text())
                    # Return list of names (keys)
                    # Capitalize them for display if they are lowercase
                    names = [k for k in labels.keys()]
                    return self.respond({"success": True, "students": names})
                except:
                    return self.respond({"success": False, "error": "failed to parse labels"})
            else:
                return self.respond({"success": True, "students": []})

        # otherwise serve static files
        return http.server.SimpleHTTPRequestHandler.do_GET(self)

    def respond(self, data, code=200):
        out = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

if __name__ == "__main__":
    PORT = 8082
    print(f"Server running at http://localhost:{PORT}")
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        httpd.serve_forever()
