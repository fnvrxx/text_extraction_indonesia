# OCR + YOLO Document Extraction System

Sistem ekstraksi data otomatis dari dokumen PDF/Excel/Word menggunakan OCR dan YOLO untuk deteksi layout dokumen. Dioptimalkan untuk **foto dokumen dengan pencahayaan rendah (low light)**.

## PR / Roadmap

- [ ] Training model dengan data dokumen Indonesia
- [x] Upgrade ke YOLOv11
- [ ] Fix issue terkait web (stuck di upload document)
- [ ] Integrasi database untuk persistensi job

## ✨ Fitur Utama

- 🔍 **OCR Hybrid**: Menggunakan Tesseract dan EasyOCR untuk akurasi maksimal
- 🎯 **YOLO Layout Detection**: Deteksi otomatis tabel, teks, dan struktur dokumen
- 🌙 **Low-Light Enhancement**: Pre-processing khusus untuk foto gelap/low light
- 📄 **Multi-Format Support**: PDF, Excel (.xlsx, .xls), Word (.docx)
- 📊 **Export ke Excel**: Hasil ekstraksi otomatis di-export ke format Excel
- 🌐 **Web Interface**: Antarmuka web modern dan responsif
- ⚡ **Real-time Progress**: Monitor progress ekstraksi secara real-time

## 🛠️ Technology Stack

### Backend

- **FastAPI**: Modern Python web framework
- **Tesseract OCR**: Engine OCR utama
- **EasyOCR**: OCR alternatif untuk akurasi lebih baik
- **YOLOv11**: Object detection untuk layout analysis
- **OpenCV**: Image processing dan enhancement
- **Pandas & OpenPyXL**: Excel processing

### Frontend

- **React 18**: Modern UI library
- **Vite**: Fast build tool
- **Axios**: HTTP client
- **React Dropzone**: File upload dengan drag & drop

## 📋 Prerequisites

- Python 3.8+
- Node.js 16+
- Tesseract OCR
- Poppler (untuk PDF to image conversion)

### Install Tesseract & Poppler (macOS)

```bash
brew install tesseract
brew install poppler
```

### Install Tesseract & Poppler (Ubuntu/Debian)

```bash
sudo apt-get install tesseract-ocr
sudo apt-get install poppler-utils
```

## 🚀 Installation

### 1. Clone Repository

```bash
git clone https://github.com/fnvrxx/text_extraction_indonesia.git
```

### 2. Setup Backend

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup Frontend

```bash
cd frontend
npm install
```

## 🎮 Usage

### Development Mode

**Terminal 1 - Backend:**

```bash
# From project root
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**

```bash
cd frontend
npm run dev
```

Akses aplikasi di: **http://localhost:3000**

### Production Mode

```bash
# Build frontend
cd frontend
npm run build

# Run backend (serves both API and frontend)
cd ..
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 📖 API Documentation

Setelah backend berjalan, akses dokumentasi API interaktif di:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Main Endpoints

- `POST /api/upload` - Upload file dokumen
- `POST /api/process/{job_id}` - Mulai proses ekstraksi
- `GET /api/status/{job_id}` - Cek status processing
- `GET /api/download/{job_id}` - Download hasil Excel
- `DELETE /api/job/{job_id}` - Hapus job dan cleanup files

## 🎨 Processing Options

- **Enhance Low-Light Images**: Aktifkan enhancement untuk foto gelap
- **Use YOLO Layout Detection**: Gunakan YOLO untuk deteksi struktur dokumen
- **Force OCR**: Paksa OCR bahkan untuk PDF text-based
- **Use Both OCR Engines**: Bandingkan hasil Tesseract dan EasyOCR (lebih lambat)

## 🔧 Image Enhancement Pipeline

Untuk foto low-light, sistem melakukan:

1. **Gamma Correction**: Meningkatkan brightness
2. **CLAHE**: Contrast Limited Adaptive Histogram Equalization
3. **Bilateral Filter**: Noise reduction dengan preservasi edges
4. **Adaptive Thresholding**: Pemisahan teks dari background
5. **Morphological Operations**: Cleanup hasil
6. **Deskewing**: Koreksi kemiringan dokumen
7. **Shadow Removal**: Menghilangkan bayangan

## 📁 Project Structure

```
text_extraction/
├── app/
│   ├── main.py                 # FastAPI application
│   ├── models/
│   │   └── schemas.py          # Pydantic models
│   ├── services/
│   │   ├── image_enhancer.py   # Image enhancement (low-light)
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
│   │   ├── components/         # React components
│   │   └── services/           # API client
│   └── package.json
├── uploads/                     # Uploaded files (auto-created)
├── results/                     # Extraction results (auto-created)
└── requirements.txt
```

## 🐳 Docker Deployment

```bash
# Build image
docker build -t ocr-yolo-app .

# Run container
docker run -p 8000:8000 ocr-yolo-app
```

## ☁️ Cloud Deployment

### Railway

1. Push code ke GitHub
2. Connect repository di Railway
3. Deploy otomatis

### Render

1. Create new Web Service
2. Connect repository
3. Set build command: `pip install -r requirements.txt && cd frontend && npm install && npm run build`
4. Set start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

## 🧪 Testing

```bash
# Test dengan sample file
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@sample.pdf"
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

MIT License

## 👨‍💻 Author

Fajar Adie Santosa
with help Claude Code

## 🙏 Acknowledgments

- Tesseract OCR Team
- EasyOCR by JaidedAI
- Ultralytics YOLOv11
- FastAPI Framework
- React Team
