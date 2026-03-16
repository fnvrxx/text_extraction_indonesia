# OCR + YOLO Document Extraction System

Sistem ekstraksi data otomatis dari dokumen PDF/Excel/Word menggunakan OCR dan YOLO untuk deteksi layout dokumen. Dioptimalkan untuk **foto dokumen dengan pencahayaan rendah (low light)**.

## PR / Roadmap

- [ ] Training model dengan data dokumen Indonesia
- [x] Upgrade ke YOLOv11
- [ ] Fix issue terkait web (stuck di upload document)
- [ ] Integrasi database untuk persistensi job

---

## End-to-End Guide

### Step 1 — Install System Dependencies

**macOS:**
```bash
brew install tesseract tesseract-lang poppler
```

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-ind tesseract-ocr-eng poppler-utils
```

Verifikasi instalasi:
```bash
tesseract --version
pdftoppm -h
```

---

### Step 2 — Clone Repository

```bash
git clone https://github.com/fnvrxx/text_extraction_indonesia.git
cd text_extraction_indonesia
```

---

### Step 3 — Setup Backend (Python)

```bash
# Buat virtual environment
python3 -m venv venv

# Aktifkan virtual environment
source venv/bin/activate        # macOS/Linux
# atau
venv\Scripts\activate           # Windows

# Install dependencies Python
pip install -r requirements.txt
```

Verifikasi backend bisa jalan:
```bash
python test_components.py
```

---

### Step 4 — Setup Frontend (React)

```bash
cd frontend
npm install
cd ..
```

---

### Step 5 — Jalankan Aplikasi

Buka **dua terminal** secara bersamaan.

**Terminal 1 — Backend:**
```bash
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 — Frontend:**
```bash
cd frontend
npm run dev
```

Akses aplikasi:
- **Web App**: http://localhost:3000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

### Step 6 — Gunakan Aplikasi (UI)

1. **Upload File**
   - Buka http://localhost:3000
   - Drag & drop file PDF / Excel / Word ke area upload
   - Atau klik untuk browse file (maks 50MB)

2. **Pilih Processing Options**
   - **Enhance Low-Light Images** — Aktifkan jika foto dokumen gelap/kurang cahaya
   - **Use YOLO Layout Detection** — Gunakan YOLO untuk deteksi tabel & struktur
   - **Force OCR** — Paksa OCR meski PDF sudah berisi teks
   - **Use Both OCR Engines** — Bandingkan Tesseract & EasyOCR (lebih lambat)

3. **Mulai Proses**
   - Klik tombol **"Start Extraction"**
   - Pantau progress bar hingga selesai

4. **Download Hasil**
   - Klik tombol **"Download Excel"**
   - File `.xlsx` berisi hasil ekstraksi teks/tabel

---

### Step 7 — Gunakan via API (Opsional)

Jika ingin menggunakan tanpa UI, gunakan curl:

**Upload file:**
```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@dokumen.pdf"
# Response: {"job_id": "abc123", ...}
```

**Mulai proses:**
```bash
curl -X POST "http://localhost:8000/api/process/abc123" \
  -H "Content-Type: application/json" \
  -d '{"enhance_images": true, "use_yolo": true, "force_ocr": false}'
```

**Cek status:**
```bash
curl "http://localhost:8000/api/status/abc123"
# Response: {"status": "completed", "progress": 100, ...}
```

**Download hasil:**
```bash
curl -O "http://localhost:8000/api/download/abc123"
```

**Lihat semua job:**
```bash
curl "http://localhost:8000/api/jobs"
```

**Hapus job:**
```bash
curl -X DELETE "http://localhost:8000/api/job/abc123"
```

---

## Troubleshooting

**Tesseract not found:**
```bash
# macOS
brew install tesseract

# Ubuntu
sudo apt-get install tesseract-ocr
```

**Poppler not found (PDF gagal diproses):**
```bash
# macOS
brew install poppler

# Ubuntu
sudo apt-get install poppler-utils
```

**Module not found / import error:**
```bash
# Pastikan virtual environment aktif
source venv/bin/activate
pip install -r requirements.txt
```

**Frontend stuck / tidak bisa upload:**
1. Pastikan backend berjalan di port 8000
2. Buka DevTools browser → tab Network → cek request ke `/api/upload`
3. Cek logs di terminal backend
4. Lihat [DEBUGGING.md](DEBUGGING.md) untuk panduan lengkap

**Progress bar tidak bergerak:**
```bash
# Cek status job secara manual
curl "http://localhost:8000/api/status/{job_id}"

# Lihat semua jobs
curl "http://localhost:8000/api/jobs"
```

---

## Docker (Alternatif)

```bash
# Build dan jalankan semua service
docker-compose up --build

# Akses di http://localhost:8000
```

---

## Cloud Deployment

### Railway
1. Push code ke GitHub
2. Connect repository di [railway.app](https://railway.app)
3. Deploy otomatis

### Render
1. Create new Web Service → connect repo
2. Build command: `pip install -r requirements.txt && cd frontend && npm install && npm run build`
3. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

---

## Fitur Utama

- **OCR Hybrid** — Tesseract + EasyOCR untuk akurasi maksimal
- **YOLO Layout Detection** — Deteksi otomatis tabel, teks, dan struktur dokumen
- **Low-Light Enhancement** — Pre-processing untuk foto gelap/low light
- **Multi-Format** — PDF, Excel (.xlsx, .xls), Word (.docx)
- **Export Excel** — Hasil ekstraksi otomatis di-export ke `.xlsx`
- **Web Interface** — UI modern dengan drag & drop
- **Real-time Progress** — Monitor progress ekstraksi secara live

### Image Enhancement Pipeline (untuk foto low-light)
1. Gamma Correction — tingkatkan brightness
2. CLAHE — Contrast Limited Adaptive Histogram Equalization
3. Bilateral Filter — noise reduction dengan preservasi edges
4. Adaptive Thresholding — pisahkan teks dari background
5. Morphological Operations — cleanup hasil
6. Deskewing — koreksi kemiringan dokumen
7. Shadow Removal — hilangkan bayangan

---

## Tech Stack

| Layer | Teknologi |
|---|---|
| Backend | FastAPI, Python 3.8+ |
| OCR | Tesseract OCR, EasyOCR |
| Detection | YOLOv11 (Ultralytics) |
| Image Processing | OpenCV |
| Data | Pandas, OpenPyXL |
| Frontend | React 18, Vite |
| HTTP Client | Axios |
| File Upload | React Dropzone |

---

## Project Structure

```
text_extraction/
├── app/
│   ├── main.py                 # FastAPI application & endpoints
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   ├── services/
│   │   ├── image_enhancer.py   # Low-light enhancement
│   │   ├── ocr_service.py      # OCR processing
│   │   ├── yolo_service.py     # YOLO layout detection
│   │   ├── pdf_processor.py    # PDF processing
│   │   ├── excel_processor.py  # Excel processing
│   │   ├── word_processor.py   # Word processing
│   │   └── export_service.py   # Excel export
│   └── utils/
│       └── file_handler.py     # File management
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main React component
│   │   ├── App.css             # Styling
│   │   ├── components/         # UI components
│   │   └── services/           # API client
│   └── package.json
├── uploads/                    # Uploaded files (auto-created)
├── results/                    # Extraction results (auto-created)
├── requirements.txt
├── QUICKSTART.md
└── DEBUGGING.md
```

---

## License

MIT License

## Author

Fajar Adie Santosa — with help of Claude Code

## Acknowledgments

- Tesseract OCR Team
- EasyOCR by JaidedAI
- Ultralytics YOLOv11
- FastAPI Framework
- React Team
