import requests
import os

url = "http://127.0.0.1:8000/analyze"
file_path = "test_fake.png"

if not os.path.exists(file_path):
    print("Test file not found, creating...")
    from PIL import Image
    Image.new('RGB', (100, 100), color = 'red').save(file_path)

with open(file_path, "rb") as f:
    files = {"file": f}
    print(f"Sending request to {url}...")
    try:
        response = requests.post(url, files=files, timeout=5)
        print("Status Code:", response.status_code)
        print("Response JSON:", response.json())
        if response.status_code == 200:
             print("SUCCESS: API Verified.")
        else:
             print("FAILURE: API Error.")
    except Exception as e:
        print(f"Error connecting: {e}")
