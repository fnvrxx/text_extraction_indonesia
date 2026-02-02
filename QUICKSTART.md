# 🚀 Quick Start Guide

## Langkah-langkah Setup Cepat

### 1. Install System Dependencies

**macOS:**
```bash
brew install tesseract tesseract-lang poppler
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-ind tesseract-ocr-eng poppler-utils
```

### 2. Setup Backend

```bash
# Buat virtual environment
python3 -m venv venv

# Aktifkan virtual environment
source venv/bin/activate  # macOS/Linux
# atau
venv\Scripts\activate  # Windows

# Install dependencies Python
pip install -r requirements.txt
```

### 3. Setup Frontend

```bash
cd frontend
npm install
cd ..
```

### 4. Jalankan Aplikasi

**Terminal 1 - Backend:**
```bash
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

### 5. Akses Aplikasi

- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API**: http://localhost:8000

## 🎯 Cara Menggunakan

1. **Upload File**
   - Drag & drop file PDF/Excel/Word
   - Atau click untuk browse file
   - Max 50MB

2. **Pilih Options**
   - ✅ **Enhance Low-Light Images**: WAJIB untuk foto gelap
   - ✅ **Use YOLO**: Untuk deteksi tabel dan layout
   - ⬜ **Force OCR**: Paksa OCR untuk semua PDF
   - ⬜ **Use Both OCR**: Bandingkan 2 engine (lebih lambat)

3. **Process**
   - Click "Start Extraction"
   - Tunggu progress bar selesai

4. **Download**
   - Click "Download Excel"
   - File akan berisi hasil ekstraksi

## 🧪 Test Cepat

```bash
# Test komponen
python test_components.py

# Test API
curl http://localhost:8000/health
```

## ⚠️ Troubleshooting

**Error: Tesseract not found**
```bash
# macOS
brew install tesseract

# Ubuntu
sudo apt-get install tesseract-ocr
```

**Error: Poppler not found**
```bash
# macOS
brew install poppler

# Ubuntu
sudo apt-get install poppler-utils
```

**Error: Module not found**
```bash
# Pastikan virtual environment aktif
source venv/bin/activate
pip install -r requirements.txt
```

## 🐳 Alternatif: Docker

```bash
# Build
docker-compose build

# Run
docker-compose up

# Akses di http://localhost:8000
```

## 📝 Tips untuk Low-Light Photos

1. **Selalu aktifkan** "Enhance Low-Light Images"
2. Format terbaik: PDF dari scan/foto
3. Resolusi minimal: 300 DPI
4. Hindari blur yang berlebihan
5. Pastikan teks terlihat (walau gelap)

## 🚀 Deploy ke Cloud

### Railway (Gratis)
1. Push ke GitHub
2. Connect di railway.app
3. Deploy otomatis
4. Dapat URL publik

### Render (Gratis)
1. Create Web Service
2. Connect repo
3. Build command: `pip install -r requirements.txt && cd frontend && npm install && npm run build`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

## 📞 Support

Jika ada masalah:
1. Check logs di terminal
2. Verify dependencies installed
3. Check file format supported
4. Review error messages

---

**Selamat mencoba! 🎉**
