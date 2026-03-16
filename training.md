 Pipeline Training YOLO — End to End
  Dokumen PDF/foto                                                                                                                                                                                               
         ↓  [Step 1] Ekstrak gambar                                                                                                                                                                            
  raw_data/images/*.jpg
         ↓  [Step 2] Anotasi manual
  raw_data/labels/*.txt  (format YOLO)
         ↓  [Step 3] Prepare dataset
  dataset/images/train|val|test
  dataset/labels/train|val|test
  dataset/dataset.yaml
         ↓  [Step 4] Training
  runs/detect/document_layout/weights/best.pt
         ↓  [Step 5] Validasi
  mAP50, Precision, Recall
         ↓  [Step 6] Deploy
  yolo_service.py → auto-load best.pt

  ---
  Step 1 — Ekstrak gambar dari PDF kamu

  # Satu file PDF
  python scripts/pdf_to_training_images.py \
      --input dokumen_saya.pdf \
      --output raw_data/images \
      --dpi 150

  # Seluruh folder PDF
  python scripts/pdf_to_training_images.py \
      --input folder_dokumen/ \
      --output raw_data/images

  ---
  Step 2 — Anotasi gambar

  Tool yang direkomendasikan: LabelImg (offline, gratis)

  pip install labelImg
  labelImg raw_data/images raw_data/labels

  Di dalam LabelImg:
  1. Tekan W → gambar bounding box
  2. Pilih class: text, table, header, footer, image, signature, stamp, form_field, title, list
  3. Ctrl+S simpan — otomatis buat file .txt di raw_data/labels/
  4. D → gambar berikutnya

  Format label YOLO (otomatis dibuat oleh LabelImg):
  # class_id  cx  cy  width  height  (semua dalam 0–1 relatif ke ukuran gambar)
  1 0.512 0.234 0.480 0.089
  0 0.512 0.450 0.860 0.320

  ▎ Minimal dataset: 50–100 gambar per class untuk hasil yang lumayan. 200–500 untuk produksi.

  Alternatif: Roboflow (online, bisa kolaborasi tim)

  Buka roboflow.com, upload gambar, anotasi di browser, export format YOLO → langsung dapat dataset.yaml.

  ---
  Step 3 — Prepare dataset

  python scripts/prepare_dataset.py \
      --images raw_data/images \
      --labels raw_data/labels \
      --output dataset

  Output:
  dataset/
  ├── images/train/   (80%)
  ├── images/val/     (15%)
  ├── images/test/    (5%)
  ├── labels/train/
  ├── labels/val/
  ├── labels/test/
  └── dataset.yaml

  ---
  Step 4 — Training

  # GPU RTX 3050 kamu → gunakan model nano atau small
  python scripts/train_yolo.py \
      --data dataset/dataset.yaml \
      --model n \          # n=nano (cepat), s=small (lebih akurat)
      --epochs 100 \
      --batch 16           # RTX 3050 6GB: aman di batch 16

  Monitoring training di terminal:
  Epoch  GPU_mem   box_loss  cls_loss  dfl_loss   Precision  Recall  mAP50
  1/100   1.2G     1.234     2.456     1.123      0.421      0.312   0.356
  ...

  ---
  Step 5 — Validasi & Metrik

  python scripts/train_yolo.py \
      --eval runs/detect/document_layout/weights/best.pt \
      --data dataset/dataset.yaml

  ┌───────────┬───────────────────────────────────────┬──────────────┐
  │  Metrik   │                 Arti                  │    Target    │
  ├───────────┼───────────────────────────────────────┼──────────────┤
  │ mAP50     │ Akurasi deteksi @ IoU 0.5             │ ≥ 0.70 bagus │
  ├───────────┼───────────────────────────────────────┼──────────────┤
  │ mAP50-95  │ Akurasi ketat (IoU 0.5–0.95)          │ ≥ 0.50 bagus │
  ├───────────┼───────────────────────────────────────┼──────────────┤
  │ Precision │ Dari semua deteksi, berapa % benar    │ ≥ 0.75       │
  ├───────────┼───────────────────────────────────────┼──────────────┤
  │ Recall    │ Dari semua objek, berapa % terdeteksi │ ≥ 0.70       │
  └───────────┴───────────────────────────────────────┴──────────────┘

  Confusion matrix & grafik otomatis tersimpan di:
  runs/detect/document_layout/
  ├── results.png        ← grafik loss & mAP per epoch
  ├── confusion_matrix.png
  ├── PR_curve.png
  └── weights/
      ├── best.pt        ← model terbaik (ini yang dipakai)
      └── last.pt

  ---
  Step 6 — Deploy ke aplikasi

  Setelah training selesai, tidak perlu ubah kode apapun. YOLOService sudah otomatis mendeteksi model terlatih:

  # yolo_service.py — sudah otomatis:
  TRAINED_MODEL_PATH = 'runs/detect/document_layout/weights/best.pt'

  # Kalau file ini ada → pakai model terlatih
  # Kalau tidak ada → fallback ke yolo11n.pt (COCO)

  Test hasil training:
  python scripts/train_yolo.py \
      --eval runs/detect/document_layout/weights/best.pt \
      --test raw_data/images/contoh_dokumen.jpg

  Atau via API setelah backend berjalan:
  curl http://localhost:8000/api/debug/yolo
  # Field "model_type" akan berubah dari "yolo11n.pt" → "best.pt"

  ---
  Tips untuk Dokumen Indonesia

  - DPI 150 saat ekstrak — cukup untuk anotasi, hemat disk. Saat training bisa pakai 300 untuk akurasi lebih tinggi
  - Rotasi ±10° sudah diset di train_yolo.py — bagus untuk foto dokumen yang miring
  - RTX 3050 6GB → batch 16 dengan model n atau s aman. Model m mungkin perlu batch 8
  - Prioritaskan anotasi class text dan table dulu karena paling sering muncul di dokumen