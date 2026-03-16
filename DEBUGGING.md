# Testing & Debugging Guide

## Masalah: Frontend Stuck di Upload

### Langkah Debugging:

#### 1. Test Backend Terlebih Dahulu

```bash
# Jalankan backend
source venv/bin/activate
uvicorn app.main:app --reload --port 8000

# Di terminal lain, test backend
python test_backend.py
```

Jika test backend berhasil, backend berfungsi dengan baik.

#### 2. Check Browser Console

Buka browser console (F12 atau Cmd+Option+I) dan lihat:
- Apakah ada error JavaScript?
- Apakah request ke API berhasil?
- Apakah response dari server benar?

#### 3. Check Network Tab

Di browser DevTools, buka tab Network:
- Lihat request ke `/api/upload`
- Lihat request ke `/api/process/{job_id}`
- Lihat request ke `/api/status/{job_id}`
- Check response dari setiap request

#### 4. Check Backend Logs

Di terminal yang menjalankan backend, lihat logs:
```
INFO:     127.0.0.1:xxxxx - "POST /api/upload HTTP/1.1" 200 OK
INFO:     Processing job xxx: excel
INFO:     Job xxx completed successfully in x.xxs
```

### Common Issues & Solutions

#### Issue 1: CORS Error
**Symptom**: Error di console tentang CORS
**Solution**: Backend sudah configured untuk allow all origins. Pastikan backend running.

#### Issue 2: 404 Not Found
**Symptom**: API endpoints return 404
**Solution**: 
- Check backend is running on port 8000
- Check frontend proxy configuration di `vite.config.js`

#### Issue 3: Processing Stuck
**Symptom**: Progress bar tidak bergerak
**Solution**:
- Check backend logs untuk error
- Check `/api/jobs` endpoint: `curl http://localhost:8000/api/jobs`
- Verify job status: `curl http://localhost:8000/api/status/{job_id}`

#### Issue 4: Dependencies Missing
**Symptom**: Import errors di backend
**Solution**:
```bash
pip install -r requirements.txt
```

#### Issue 5: Tesseract Not Found
**Symptom**: Error about tesseract
**Solution**:
```bash
# macOS
brew install tesseract

# Ubuntu
sudo apt-get install tesseract-ocr
```

### Manual Testing Steps

1. **Start Backend**
```bash
source venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

2. **Test Health**
```bash
curl http://localhost:8000/health
# Should return: {"status":"healthy"}
```

3. **Test Upload** (create test.xlsx first)
```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@test.xlsx"
# Should return job_id
```

4. **Test Process**
```bash
curl -X POST "http://localhost:8000/api/process/{job_id}" \
  -H "Content-Type: application/json" \
  -d '{"enhance_images":true,"use_yolo":false}'
```

5. **Check Status**
```bash
curl "http://localhost:8000/api/status/{job_id}"
```

6. **List All Jobs**
```bash
curl "http://localhost:8000/api/jobs"
```

### Frontend Debugging

Dengan update terbaru, frontend sekarang memiliki console.log di:
- Upload process
- Job ID setting
- Status polling
- Completion/failure

Check browser console untuk melihat flow lengkap.

### Quick Fix Checklist

- [x] Backend running di port 8000?
- [x] Frontend running di port 3000?
- [x] Dependencies installed (pip install -r requirements.txt) (Syarat harus python3)?
- [x] Tesseract installed?
- [x] Browser console clear dari errors?
- [x] Network requests successful (200 status)?
- [x] Backend logs showing processing?

### Get Help

Jika masih stuck:
1. Check backend logs
2. Check browser console
3. Run `python test_backend.py`
4. Check `/api/jobs` endpoint untuk status semua jobs
