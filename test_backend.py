"""
Simple test script to verify backend is working
Creates a simple test file and processes it
"""
import requests
import time
import sys
from pathlib import Path

# Create a simple test Excel file
try:
    import openpyxl
    
    # Create test Excel
    wb = openpyxl.Workbook()
    ws = wb.active
    ws['A1'] = 'Name'
    ws['B1'] = 'Age'
    ws['A2'] = 'John'
    ws['B2'] = 25
    ws['A3'] = 'Jane'
    ws['B3'] = 30
    
    test_file = 'test_sample.xlsx'
    wb.save(test_file)
    print(f"✓ Created test file: {test_file}")
    
except ImportError:
    print("✗ openpyxl not installed. Install with: pip install openpyxl")
    sys.exit(1)

# Test backend
BASE_URL = "http://localhost:8000"

print("\n" + "="*50)
print("Testing Backend API")
print("="*50)

# 1. Health check
print("\n1. Testing health endpoint...")
try:
    response = requests.get(f"{BASE_URL}/health")
    if response.status_code == 200:
        print("✓ Health check passed")
    else:
        print(f"✗ Health check failed: {response.status_code}")
        sys.exit(1)
except Exception as e:
    print(f"✗ Cannot connect to backend: {e}")
    print("  Make sure backend is running: uvicorn app.main:app --reload")
    sys.exit(1)

# 2. Upload file
print("\n2. Uploading test file...")
try:
    with open(test_file, 'rb') as f:
        files = {'file': (test_file, f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
        response = requests.post(f"{BASE_URL}/api/upload", files=files)
    
    if response.status_code == 200:
        upload_data = response.json()
        job_id = upload_data['job_id']
        print(f"✓ Upload successful")
        print(f"  Job ID: {job_id}")
        print(f"  Filename: {upload_data['filename']}")
    else:
        print(f"✗ Upload failed: {response.status_code}")
        print(f"  Response: {response.text}")
        sys.exit(1)
except Exception as e:
    print(f"✗ Upload error: {e}")
    sys.exit(1)

# 3. Start processing
print("\n3. Starting processing...")
try:
    response = requests.post(
        f"{BASE_URL}/api/process/{job_id}",
        json={
            "enhance_images": True,
            "use_yolo": False,  # Skip YOLO for Excel
            "force_ocr": False,
            "use_both_ocr": False
        }
    )
    
    if response.status_code == 200:
        print("✓ Processing started")
    else:
        print(f"✗ Processing failed to start: {response.status_code}")
        print(f"  Response: {response.text}")
        sys.exit(1)
except Exception as e:
    print(f"✗ Processing error: {e}")
    sys.exit(1)

# 4. Poll status
print("\n4. Polling status...")
max_attempts = 30
attempt = 0

while attempt < max_attempts:
    try:
        response = requests.get(f"{BASE_URL}/api/status/{job_id}")
        if response.status_code == 200:
            status_data = response.json()
            status = status_data['status']
            progress = status_data['progress']
            
            print(f"  Status: {status} ({progress}%)")
            
            if status == 'completed':
                print("✓ Processing completed!")
                print(f"  Result: {status_data.get('result')}")
                break
            elif status == 'failed':
                print(f"✗ Processing failed: {status_data.get('error')}")
                sys.exit(1)
            
            time.sleep(2)
            attempt += 1
        else:
            print(f"✗ Status check failed: {response.status_code}")
            sys.exit(1)
    except Exception as e:
        print(f"✗ Status check error: {e}")
        sys.exit(1)

if attempt >= max_attempts:
    print("✗ Timeout waiting for processing")
    sys.exit(1)

# 5. Check jobs endpoint
print("\n5. Checking jobs endpoint...")
try:
    response = requests.get(f"{BASE_URL}/api/jobs")
    if response.status_code == 200:
        jobs_data = response.json()
        print(f"✓ Total jobs: {jobs_data['total_jobs']}")
        for job in jobs_data['jobs']:
            print(f"  - {job['filename']}: {job['status']}")
    else:
        print(f"✗ Jobs endpoint failed: {response.status_code}")
except Exception as e:
    print(f"✗ Jobs check error: {e}")

# Cleanup
print("\n6. Cleaning up...")
try:
    Path(test_file).unlink()
    print(f"✓ Removed test file")
except:
    pass

print("\n" + "="*50)
print("✓ All tests passed!")
print("="*50)
print("\nBackend is working correctly!")
print("You can now test the frontend at http://localhost:3000")
