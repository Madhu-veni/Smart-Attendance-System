import requests
import json

url = "http://localhost:8000/api/save-attendance"
payload = {
    "rows": [
        {"name": "Madhu", "status": "Present"},
        {"name": "Ashika", "status": "Absent"}
    ],
    "time": "10:00 AM"
}
try:
    res = requests.post(url, json=payload)
    print(res.json())
except Exception as e:
    print(e)
