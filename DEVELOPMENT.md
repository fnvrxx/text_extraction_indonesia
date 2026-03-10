# Panduan Pengembangan (Development Guide)

## Arsitektur Sistem

```
                    +-------------------+
                    |    Frontend       |
                    |  React + Vite     |
                    |  (port 3000)      |
                    +--------+----------+
                             |
                         HTTP/REST
                             |
                    +--------v----------+
                    |    FastAPI App     |
                    |   app/main.py     |
                    |  (port 8000)      |
                    +--------+----------+
                             |
              +--------------+--------------+
              |              |              |
     +--------v--+   +------v-----+  +-----v------+
     | PDF       |   | Excel      |  | Word       |
     | Processor |   | Processor  |  | Processor  |
     +---------+-+   +------+-----+  +-----+------+
               |            |               |
     +---------v------------v---------------v------+
     |              Service Layer                   |
     |  +-------------+  +-----------+              |
     |  | YOLO Service|  | OCR       |              |
     |  | (Layout     |  | Service   |              |
     |  |  Detection) |  | (Hybrid)  |              |
     |  +------+------+  +-----+-----+              |
     |         |                |                    |
     |  +------v------+  +-----v------+              |
     |  | YOLOv11     |  | Tesseract  |              |
     |  |             |  | EasyOCR    |              |
     |  +-------------+  +------------+              |
     |                                               |
     |  +-------------------+  +-----------+         |
     |  | Image Enhancer    |  | Export    |         |
     |  | (Low-light)       |  | Service  |         |
     |  +-------------------+  +-----------+         |
     +-----------------------------------------------+
```

## Alur Kerja (Workflow)

```
Upload File -> Validasi -> Simpan -> Generate Job ID
                                          |
                                    Process (Background Task)
                                          |
                          +---------------+----------------+
                          |               |                |
                        PDF?           Excel?           Word?
                          |               |                |
                   Text-based?      openpyxl +       python-docx
                     |       |      pandas             |
                    Yes      No                  Extract paragraphs
                     |       |                   + tables
                 pdfplumber  pdf2image
                     |       -> Image
                     |          |
                     |    Image Enhancer (optional)
                     |          |
                     |    YOLO Layout Detection (optional)
                     |          |
                     |    OCR (Tesseract / EasyOCR / Hybrid)
                     |          |
                     +-----+----+
                           |
                     Export ke Excel
                           |
                     Job COMPLETED
```

## Struktur File

```
text_extraction/
├── app/
│   ├── __init__.py
│   ├── main.py                  # Endpoint definitions, job management
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py           # Pydantic models (request/response)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── yolo_service.py      # YOLOv11 layout detection
│   │   ├── ocr_service.py       # OCR hybrid (Tesseract + EasyOCR)
│   │   ├── image_enhancer.py    # Low-light image enhancement pipeline
│   │   ├── pdf_processor.py     # PDF text extraction + OCR fallback
│   │   ├── excel_processor.py   # Excel data extraction
│   │   ├── word_processor.py    # Word document extraction
│   │   └── export_service.py    # Export results ke Excel
│   └── utils/
│       ├── __init__.py
│       └── file_handler.py      # Upload, validation, cleanup
├── scripts/
│   ├── prepare_dataset.py       # YOLO dataset preparation
│   └── train_yolo.py            # YOLO model training
├── frontend/                    # React + Vite frontend
├── uploads/                     # File uploads (auto-created)
├── results/                     # Processing results (auto-created)
├── models/                      # Custom YOLO models (buat manual)
├── requirements.txt
├── docker-compose.yml
└── railway.json
```

## Setup Development Environment

### 1. Prerequisites

```bash
# macOS
brew install python@3.10 tesseract poppler node

# Ubuntu/Debian
sudo apt-get install python3.10 python3.10-venv tesseract-ocr \
    tesseract-ocr-ind poppler-utils nodejs npm
```

### 2. Backend Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Frontend Setup

```bash
cd frontend
npm install
cd ..
```

### 4. Jalankan Development Server

```bash
# Terminal 1 - Backend (auto-reload)
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2 - Frontend
cd frontend
npm run dev
```

### 5. Verifikasi

```bash
# Test komponen
python test_components.py

# Test API (backend harus running)
python test_backend.py

# API Docs
open http://localhost:8000/docs
```

---

## Panduan Pengembangan Per Modul

### 1. Menambah Format File Baru

**Contoh: Menambah support CSV**

a. Buat processor baru `app/services/csv_processor.py`:
```python
import pandas as pd
from typing import Dict

class CSVProcessor:
    def process_csv(self, file_path: str) -> Dict:
        df = pd.read_csv(file_path)
        return {
            'success': True,
            'file_type': 'csv',
            'data': df.to_dict(orient='records'),
            'columns': list(df.columns),
            'rows': len(df)
        }
```

b. Update `app/utils/file_handler.py` - tambah extension:
```python
ALLOWED_EXTENSIONS = {
    ...
    'csv': ['.csv'],
}
```

c. Update `app/main.py` - import dan gunakan processor:
```python
from app.services.csv_processor import CSVProcessor
csv_processor = CSVProcessor()

# Di process_document():
elif file_type == 'csv':
    result = csv_processor.process_csv(file_path)
```

d. Update `app/services/export_service.py` - tambah export handler:
```python
elif data.get('file_type') == 'csv':
    self._export_csv_data(wb, data)
```

### 2. Menambah OCR Engine Baru

Edit `app/services/ocr_service.py`:

```python
def extract_text_new_engine(self, image: np.ndarray) -> Dict[str, Any]:
    # Implementasi engine baru
    return {
        'engine': 'new_engine',
        'text': extracted_text,
        'confidence': confidence,
        'words': words_data
    }
```

Kemudian integrasikan di `extract_text_hybrid()`.

### 3. Mengganti/Upgrade YOLO Model

**Menggunakan custom trained model:**

```bash
# Copy model ke folder models/
mkdir -p models
cp path/to/best.pt models/document_layout.pt
```

Lalu update inisialisasi di `app/main.py` atau `pdf_processor.py`:
```python
yolo_service = YOLOService(model_path='models/document_layout.pt')
```

**Training model baru:**
```bash
# Siapkan dataset
python scripts/prepare_dataset.py

# Train
python scripts/train_yolo.py --data dataset/dataset.yaml --model n --epochs 100
```

### 4. Menambah Enhancement Pipeline

Edit `app/services/image_enhancer.py`:

```python
def custom_enhancement(self, image: np.ndarray) -> np.ndarray:
    # Tambah step enhancement baru
    ...
    return enhanced_image
```

Integrasikan di `process_for_ocr()`.

### 5. Menambah Database (Persistensi Job)

Saat ini job disimpan di memory (`Dict`). Untuk production:

a. Install SQLAlchemy:
```bash
pip install sqlalchemy aiosqlite
```

b. Buat model database `app/models/database.py`:
```python
from sqlalchemy import Column, String, Integer, Enum, DateTime
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Job(Base):
    __tablename__ = 'jobs'
    id = Column(String, primary_key=True)
    filename = Column(String)
    file_type = Column(String)
    status = Column(String, default='pending')
    progress = Column(Integer, default=0)
    result = Column(String, nullable=True)
    error = Column(String, nullable=True)
    created_at = Column(DateTime)
```

c. Ganti `jobs: Dict` di `main.py` dengan database queries.

### 6. Menambah Authentication

```bash
pip install python-jose[cryptography] passlib[bcrypt]
```

Buat middleware atau dependency injection di FastAPI:
```python
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def verify_token(credentials = Depends(security)):
    # Validasi JWT token
    ...
```

---

## API Reference

### POST /api/upload

Upload dokumen untuk diproses.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (required) - File dokumen (PDF/Excel/Word/Image)
- Max size: 50MB

**Response (200):**
```json
{
    "success": true,
    "job_id": "uuid-string",
    "filename": "document.pdf",
    "file_type": "pdf",
    "message": "File uploaded successfully"
}
```

### POST /api/process/{job_id}

Mulai proses ekstraksi.

**Request Body (JSON, optional):**
```json
{
    "use_yolo": true,
    "enhance_images": true,
    "force_ocr": false,
    "use_both_ocr": false
}
```

**Response (200):**
```json
{
    "message": "Processing started",
    "job_id": "uuid-string"
}
```

### GET /api/status/{job_id}

Cek status processing.

**Response (200):**
```json
{
    "job_id": "uuid-string",
    "status": "processing",
    "progress": 70,
    "message": "Status: processing",
    "result": null,
    "error": null
}
```

**Status values:** `pending`, `processing`, `completed`, `failed`

### GET /api/download/{job_id}

Download hasil ekstraksi sebagai file Excel.

**Response:** File Excel (.xlsx)

### DELETE /api/job/{job_id}

Hapus job dan bersihkan file terkait.

### GET /api/jobs

List semua jobs (debug endpoint).

### GET /health

Health check endpoint.

---

## Testing

### Unit Test (Komponen)

```bash
python test_components.py
```

Test ini memverifikasi:
- Image enhancement pipeline
- OCR service initialization

### Integration Test (API)

```bash
# Pastikan backend running
uvicorn app.main:app --reload --port 8000

# Jalankan test
python test_backend.py
```

Test ini memverifikasi:
- Health check endpoint
- File upload
- Processing pipeline
- Status polling
- Jobs listing

### Manual Testing

```bash
# Upload file
curl -X POST http://localhost:8000/api/upload -F "file=@document.pdf"

# Proses (ganti JOB_ID)
curl -X POST http://localhost:8000/api/process/JOB_ID \
  -H "Content-Type: application/json" \
  -d '{"use_yolo": true, "enhance_images": true}'

# Cek status
curl http://localhost:8000/api/status/JOB_ID

# Download hasil
curl -o result.xlsx http://localhost:8000/api/download/JOB_ID
```

---

## Deployment

### Docker

```bash
docker-compose build
docker-compose up -d
```

### Railway

1. Push ke GitHub
2. Connect di railway.app
3. Auto-deploy dari `main` branch

### Render

Build command:
```
pip install -r requirements.txt && cd frontend && npm install && npm run build
```

Start command:
```
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

---

## Known Issues & Limitasi

1. **In-memory job storage**: Jobs hilang saat server restart. Solusi: implementasi database.
2. **No authentication**: Semua endpoint publik. Solusi: tambah JWT auth.
3. **No rate limiting**: Bisa di-abuse. Solusi: tambah rate limiter middleware.
4. **YOLO general model**: Default model (`yolo11n.pt`) untuk general object detection, bukan document layout. Solusi: train custom model dengan data dokumen Indonesia.
5. **Sinkron processing besar**: File besar bisa timeout. Solusi: implementasi WebSocket untuk progress real-time.

---

## Konvensi Kode

- **Python**: PEP 8, type hints wajib, docstrings untuk semua public methods
- **Naming**: snake_case untuk fungsi/variabel, PascalCase untuk class
- **Logging**: Gunakan `logger` (bukan `print`) di semua service
- **Error handling**: Return dict `{'success': False, 'error': str(e)}` daripada raise exception di service layer
- **Imports**: stdlib > third-party > local, dipisah baris kosong
