import urllib.request
import urllib.parse
import json
import os
import mimetypes
import uuid

BASE_URL = "http://localhost:8081"
IMG_PATH = "group_photo.jpg"

def run_test():
    print(f"Testing against {BASE_URL}...")
    
    if not os.path.exists(IMG_PATH):
        print(f"❌ '{IMG_PATH}' not found.")
        return

    # 1. Upload (Multipart manual construction)
    boundary = uuid.uuid4().hex
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    
    with open(IMG_PATH, 'rb') as f:
        file_content = f.read()
    
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="upload.jpg"\r\n'
        f"Content-Type: image/jpeg\r\n\r\n"
    ).encode() + file_content + f"\r\n--{boundary}--\r\n".encode()

    print("Uploading image...")
    req = urllib.request.Request(f"{BASE_URL}/api/upload", data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req) as res:
            print(f"Upload Response: {res.status} {res.read().decode()}")
    except Exception as e:
        print(f"❌ Upload failed: {e}")
        return

    # 2. Recognize
    print("Requesting Recognition...")
    try:
        with urllib.request.urlopen(f"{BASE_URL}/api/start-recognition") as res:
            raw = res.read().decode()
            print(f"Recognition Raw Text: '{raw}'")
            try:
                data = json.loads(raw)
                if data.get("success"):
                    print("✅ TEST PASSED: Recognition successful")
                    print(json.dumps(data, indent=2))
                else:
                    print(f"❌ TEST FAILED: Server returned error: {data.get('error')}")
            except:
                 print("❌ TEST FAILED: Invalid JSON")
    except Exception as e:
        print(f"❌ Recognition Request failed: {e}")

if __name__ == "__main__":
    run_test()
