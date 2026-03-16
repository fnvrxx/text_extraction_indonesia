# OCR + YOLO Document Extraction System

Sistem ekstraksi data otomatis dari dokumen PDF, Excel, dan Word menggunakan OCR hybrid dan YOLO untuk deteksi layout. Dioptimalkan untuk **foto dokumen dengan pencahayaan rendah (low-light)** dan **dokumen berbahasa Indonesia**.

---

## Fitur Utama

| Fitur | Keterangan |
|---|---|
| OCR Hybrid | Tesseract + EasyOCR — otomatis pilih hasil terbaik |
| YOLO Layout Detection | Deteksi teks, tabel, header, footer, gambar, stempel, tanda tangan |
| Low-Light Enhancement | 7-stage pipeline: gamma, CLAHE, bilateral filter, adaptive threshold, morphology, deskew, shadow removal |
| Multi-Format | PDF (teks & scan), Excel (.xlsx/.xls), Word (.docx) |
| Preview Inline | Lihat hasil ekstraksi langsung di browser sebelum download |
| Export Excel | Semua hasil otomatis di-export ke `.xlsx` |
| Web Interface | UI drag & drop dengan progress real-time |
| REST API | Full API dengan Swagger docs di `/docs` |

---

## Tech Stack

| Layer | Teknologi | Versi |
|---|---|---|
| Backend | FastAPI | 0.109.0 |
| Runtime | Python | 3.12+ |
| OCR | Tesseract OCR + EasyOCR | - |
| Detection | YOLOv11 (Ultralytics) | 8.3.0+ |
| Computer Vision | OpenCV | 4.9.0+ |
| Data | Pandas + OpenPyXL | - |
| Frontend | React + Vite | 18.2 + 5.0 |
| HTTP Client | Axios | - |

---

## Prasyarat Sistem

| Komponen | Minimum | Catatan |
|---|---|---|
| Python | 3.10+ | Disarankan 3.12 |
| Node.js | 18+ | Untuk frontend |
| RAM | 4 GB | 8 GB disarankan untuk EasyOCR |
| GPU (opsional) | NVIDIA CUDA | Mempercepat OCR & training YOLO |
| OS | Linux / macOS / Windows (WSL2) | WSL2 direkomendasikan untuk Windows |

---

## Setup & Menjalankan Aplikasi

### 1. Install System Dependencies

**Ubuntu / Debian / WSL2:**
```bash
sudo apt-get update
sudo apt-get install -y \
    tesseract-ocr \
    tesseract-ocr-ind \
    tesseract-ocr-eng \
    poppler-utils \
    libgl1-mesa-glx \
    libglib2.0-0
```

**macOS:**
```bash
brew install tesseract tesseract-lang poppler
```

Verifikasi:
```bash
tesseract --version     # harus muncul versi
pdftoppm -h             # harus muncul help poppler
```

---

### 2. Clone Repository

```bash
git clone https://github.com/fnvrxx/text_extraction_indonesia.git
cd text_extraction_indonesia
```

---

### 3. Setup Backend

```bash
# Buat virtual environment
python3 -m venv venv

# Aktifkan
source venv/bin/activate          # Linux / macOS / WSL2
# atau
venv\Scripts\activate             # Windows (CMD)

# Install dependencies
pip install -r requirements.txt
```

Verifikasi komponen backend:
```bash
python test_components.py
```

Output yang diharapkan:
```
✓ Image enhancement OK
✓ OCR Service initialized
✓ Tesseract working
```

---

### 4. Setup Frontend

```bash
cd frontend
npm install
cd ..
```

---

### 5. Jalankan Aplikasi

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

Akses:
| URL | Keterangan |
|---|---|
| http://localhost:5173 | Web App (UI) |
| http://localhost:8000/docs | Swagger API Docs |
| http://localhost:8000/health | Health check |
| http://localhost:8000/api/debug/yolo | Status YOLO |

---

### 6. Cara Pakai (UI)

1. **Upload** — Drag & drop file PDF / Excel / Word (maks 50 MB)
2. **Pilih opsi processing:**
   - `Enhance Low-Light` — aktifkan untuk foto dokumen gelap
   - `Use YOLO Layout Detection` — deteksi struktur layout otomatis
   - `Force OCR` — paksa OCR meski PDF sudah berisi teks digital
   - `Use Both OCR Engines` — bandingkan Tesseract & EasyOCR (lebih lambat, lebih akurat)
3. **Klik "Start Extraction"** — pantau progress bar
4. **Preview** — klik "Show Extracted Content" untuk melihat hasil sebelum download
5. **Download** — klik "Download Excel" untuk file `.xlsx`

---

### 7. Cara Pakai (API)

```bash
# Upload file
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@dokumen.pdf"
# → {"job_id": "abc123", ...}

# Mulai proses
curl -X POST "http://localhost:8000/api/process/abc123" \
  -H "Content-Type: application/json" \
  -d '{"enhance_images": true, "use_yolo": true, "force_ocr": false}'

# Cek status
curl "http://localhost:8000/api/status/abc123"
# → {"status": "completed", "progress": 100, ...}

# Preview hasil (JSON)
curl "http://localhost:8000/api/preview/abc123"

# Download Excel
curl -O "http://localhost:8000/api/download/abc123"

# Lihat semua job
curl "http://localhost:8000/api/jobs"

# Hapus job
curl -X DELETE "http://localhost:8000/api/job/abc123"
```

---

## Training YOLO (Custom Document Layout)

Model default (`yolo11n.pt`) adalah model COCO umum. Untuk deteksi layout dokumen yang akurat, lakukan training custom.

### Class yang Tersedia

| ID | Class | Keterangan |
|---|---|---|
| 0 | text | Paragraf / blok teks |
| 1 | table | Tabel data |
| 2 | header | Header halaman |
| 3 | footer | Footer halaman |
| 4 | image | Gambar / foto dalam dokumen |
| 5 | signature | Tanda tangan |
| 6 | stamp | Cap / stempel |
| 7 | form_field | Kolom form / isian |
| 8 | title | Judul dokumen |
| 9 | list | Daftar bullet / nomor |

### Pipeline Training

```
PDF dokumen → ekstrak gambar → anotasi → split dataset → training → validasi → deploy
```

#### Step 1 — Ekstrak gambar dari PDF

```bash
# Satu file
python scripts/pdf_to_training_images.py \
    --input dokumen.pdf \
    --output raw_data/images

# Seluruh folder
python scripts/pdf_to_training_images.py \
    --input folder_dokumen/ \
    --output raw_data/images \
    --dpi 150
```

#### Step 2 — Anotasi

Install **LabelImg** (offline, gratis):
```bash
pip install labelImg
labelImg raw_data/images raw_data/labels
```

Shortcut LabelImg:
- `W` → gambar bounding box
- `Ctrl+S` → simpan label
- `D` / `A` → gambar berikutnya / sebelumnya

> Simpan output sebagai format **YOLO**. LabelImg otomatis buat file `.txt` per gambar di `raw_data/labels/`.

**Minimal dataset yang disarankan:** 50–100 gambar per class untuk percobaan, 300–500 untuk produksi.

#### Step 3 — Prepare dataset

```bash
python scripts/prepare_dataset.py \
    --images raw_data/images \
    --labels raw_data/labels \
    --output dataset
```

Struktur output:
```
dataset/
├── images/train/    (80%)
├── images/val/      (15%)
├── images/test/     (5%)
├── labels/train|val|test/
└── dataset.yaml
```

#### Step 4 — Training

```bash
# GPU RTX 3050 / 4GB+ VRAM → model nano, batch 16
python scripts/train_yolo.py \
    --data dataset/dataset.yaml \
    --model n \
    --epochs 100 \
    --batch 16

# CPU only → model nano, batch lebih kecil
python scripts/train_yolo.py \
    --data dataset/dataset.yaml \
    --model n \
    --epochs 50 \
    --batch 4
```

Progress training tampil di terminal (loss, mAP per epoch).

#### Step 5 — Validasi

```bash
python scripts/train_yolo.py \
    --eval runs/detect/document_layout/weights/best.pt \
    --data dataset/dataset.yaml
```

Metrik hasil:

| Metrik | Arti | Target |
|---|---|---|
| mAP50 | Akurasi deteksi @ IoU 0.5 | ≥ 0.70 |
| mAP50-95 | Akurasi ketat | ≥ 0.50 |
| Precision | Dari deteksi, berapa % benar | ≥ 0.75 |
| Recall | Dari semua objek, berapa % terdeteksi | ≥ 0.70 |

Grafik dan confusion matrix tersimpan di `runs/detect/document_layout/`.

#### Step 6 — Deploy model terlatih

Tidak perlu ubah kode. `YOLOService` otomatis mendeteksi model terlatih:

```
# Jika file ini ada → dipakai otomatis:
runs/detect/document_layout/weights/best.pt
```

Verifikasi via API:
```bash
curl http://localhost:8000/api/debug/yolo
```

---

## Troubleshooting

### Backend tidak bisa start

```bash
# Cek dependency
pip install -r requirements.txt

# Cek tesseract
tesseract --version

# Cek poppler (untuk PDF)
pdftoppm -h
```

### Frontend tidak bisa akses backend (CORS / 404)

```bash
# Pastikan backend jalan di port 8000
curl http://localhost:8000/health
# → {"status": "healthy"}
```

Cek `frontend/vite.config.js` — proxy harus mengarah ke `http://localhost:8000`.

### Processing stuck / progress tidak bergerak

```bash
# Lihat semua job
curl http://localhost:8000/api/jobs

# Cek status job spesifik
curl http://localhost:8000/api/status/{job_id}

# Cek backend logs di terminal
```

### YOLO detect 0 region

Ini normal untuk model default (COCO). PDF tetap diproses via fallback whole-page OCR.
Untuk deteksi layout yang akurat, lakukan [Training YOLO](#training-yolo-custom-document-layout).

Cek status YOLO:
```bash
curl http://localhost:8000/api/debug/yolo
```

### EasyOCR lambat saat pertama kali

EasyOCR mengunduh model (~100MB) saat pertama dipakai. Setelah itu tersimpan di cache.

### WSL2 — GUI LabelImg tidak muncul

Install X server di Windows (VcXsrv atau WSLg di Windows 11):
```bash
# Windows 11 — WSLg sudah built-in, langsung jalankan:
labelImg raw_data/images raw_data/labels
```

---

## API Endpoints

| Method | Endpoint | Keterangan |
|---|---|---|
| GET | `/` | Info API |
| GET | `/health` | Health check |
| POST | `/api/upload` | Upload file |
| POST | `/api/process/{job_id}` | Mulai processing |
| GET | `/api/status/{job_id}` | Cek status job |
| GET | `/api/preview/{job_id}` | Preview hasil ekstraksi (JSON) |
| GET | `/api/download/{job_id}` | Download hasil Excel |
| GET | `/api/jobs` | List semua job |
| DELETE | `/api/job/{job_id}` | Hapus job |
| GET | `/api/debug/yolo` | Diagnostik YOLO |

---

## Project Structure

```
text_extraction_indonesia/
├── app/
│   ├── main.py                  # FastAPI app, semua endpoints
│   ├── models/
│   │   └── schemas.py           # Pydantic schemas
│   ├── services/
│   │   ├── yolo_service.py      # YOLO layout detection
│   │   ├── ocr_service.py       # OCR (Tesseract + EasyOCR)
│   │   ├── image_enhancer.py    # Low-light enhancement pipeline
│   │   ├── pdf_processor.py     # PDF processing + fallback OCR
│   │   ├── excel_processor.py   # Excel processing
│   │   ├── word_processor.py    # Word processing
│   │   └── export_service.py    # Export ke Excel
│   └── utils/
│       └── file_handler.py      # Upload / cleanup files
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Main component
│   │   ├── App.css              # Global styles
│   │   ├── components/
│   │   │   ├── FileUpload.jsx
│   │   │   ├── ProcessingOptions.jsx
│   │   │   ├── ProgressBar.jsx
│   │   │   └── ResultPreview.jsx   # Preview inline hasil ekstraksi
│   │   └── services/
│   │       └── api.js           # API client (axios)
│   ├── vite.config.js
│   └── package.json
├── scripts/
│   ├── pdf_to_training_images.py   # Ekstrak PDF → gambar untuk anotasi
│   ├── prepare_dataset.py          # Siapkan dataset YOLO (split train/val/test)
│   └── train_yolo.py               # Training, evaluasi, test model
├── test_backend.py              # End-to-end API test
├── test_components.py           # Unit test komponen backend
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── DEBUGGING.md                 # Panduan debugging detail
└── README.md
```

---

## Docker

```bash
# Build dan jalankan semua service
docker-compose up --build

# Akses di http://localhost:8000
```

---

## Deployment

### Railway

```bash
# Push ke GitHub, lalu connect repo di railway.app
git push origin main
```

### Render

- Build command: `pip install -r requirements.txt && cd frontend && npm install && npm run build`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

---

## Roadmap

- [x] Backend FastAPI + OCR hybrid (Tesseract + EasyOCR)
- [x] YOLO layout detection dengan fallback OCR
- [x] Low-light image enhancement (7-stage)
- [x] Web UI drag & drop + real-time progress
- [x] Preview inline hasil ekstraksi
- [x] Training pipeline YOLO (scripts lengkap)
- [x] Debug endpoint `/api/debug/yolo`
- [ ] Training model dengan dataset dokumen Indonesia
- [ ] Fine-tune augmentation untuk foto low-light yang ekstrem
- [ ] Batch processing (multiple files sekaligus)
- [ ] Authentication & multi-user support

---

## License

MIT License

## Author

Fajar Adie Santosa — with help of Claude Code

## Acknowledgments

- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)
- [EasyOCR by JaidedAI](https://github.com/JaidedAI/EasyOCR)
- [Ultralytics YOLOv11](https://github.com/ultralytics/ultralytics)
- [FastAPI](https://fastapi.tiangolo.com)
- [React](https://react.dev)
