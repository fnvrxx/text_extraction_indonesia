# Training Custom YOLO Model untuk Document Layouts Indonesia

## 📋 Overview

Panduan lengkap untuk melatih custom YOLOv11 model yang dapat mendeteksi elemen-elemen dokumen Indonesia seperti:
- Tabel
- Paragraf teks
- Header/Footer
- Gambar/Foto
- Tanda tangan
- Stempel
- Formulir fields

## 🎯 Mengapa Custom Model?

**Pre-trained YOLO** (seperti YOLOv11n) dilatih untuk general object detection (mobil, orang, dll), bukan untuk document layouts.

**Custom Model** akan:
- ✅ Lebih akurat untuk dokumen Indonesia
- ✅ Mengenali elemen spesifik (KTP, formulir, invoice Indonesia)
- ✅ Better performance untuk low-quality scans
- ✅ Dapat detect tanda tangan dan stempel

---

## 📊 Step 1: Persiapan Dataset

### 1.1 Kumpulkan Dokumen Sample

**Target**: Minimal 500-1000 gambar dokumen Indonesia

**Sumber**:
- Scan dokumen pribadi (KTP, SIM, NPWP)
- Invoice/faktur perusahaan
- Formulir pemerintah
- Surat resmi
- Dokumen akademik
- Screenshot dokumen digital

**Diversitas penting**:
- ✅ Berbagai jenis dokumen
- ✅ Berbagai kualitas (HD, low-res, blur)
- ✅ Berbagai pencahayaan (terang, gelap, shadow)
- ✅ Berbagai orientasi (portrait, landscape, miring)

### 1.2 Struktur Folder Dataset

```
dataset/
├── images/
│   ├── train/          # 80% data
│   │   ├── doc001.jpg
│   │   ├── doc002.jpg
│   │   └── ...
│   ├── val/            # 15% data
│   │   ├── doc101.jpg
│   │   └── ...
│   └── test/           # 5% data
│       ├── doc201.jpg
│       └── ...
└── labels/
    ├── train/
    │   ├── doc001.txt
    │   ├── doc002.txt
    │   └── ...
    ├── val/
    │   ├── doc101.txt
    │   └── ...
    └── test/
        ├── doc201.txt
        └── ...
```

---

## 🏷️ Step 2: Annotation (Labeling)

### 2.1 Install Label Tool

**Rekomendasi**: LabelImg atau Roboflow

```bash
# Install LabelImg
pip install labelImg

# Run
labelImg
```

**Atau gunakan Roboflow** (web-based, lebih mudah):
- https://roboflow.com
- Free tier: 10,000 images
- Auto-split train/val/test
- Export ke YOLO format

### 2.2 Define Classes

Buat file `classes.txt`:
```
text
table
header
footer
image
signature
stamp
form_field
title
list
```

### 2.3 Annotation Format (YOLO)

Setiap gambar `doc001.jpg` harus punya file label `doc001.txt`:

```
# Format: class_id center_x center_y width height (normalized 0-1)
0 0.5 0.1 0.8 0.05    # text di atas
1 0.5 0.5 0.9 0.3     # table di tengah
2 0.5 0.9 0.8 0.05    # footer di bawah
```

**Contoh annotation**:
```
# doc001.txt
0 0.156 0.234 0.312 0.089   # text paragraph
0 0.456 0.345 0.412 0.112   # text paragraph
1 0.500 0.600 0.850 0.250   # table
6 0.750 0.850 0.150 0.100   # stamp
```

### 2.4 Tips Annotation

1. **Konsisten**: Gunakan definisi class yang sama
2. **Tight boxes**: Bounding box pas dengan elemen
3. **Overlap OK**: Boleh overlap jika memang overlapping
4. **Quality over quantity**: 500 images well-annotated > 2000 poorly annotated

---

## 🔧 Step 3: Setup Training Environment

### 3.1 Install Dependencies

```bash
# Create environment
conda create -n yolo-train python=3.10
conda activate yolo-train

# Install ultralytics
pip install ultralytics

# Install additional tools
pip install opencv-python pillow matplotlib
```

### 3.2 Verify GPU (Optional tapi recommended)

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU: {torch.cuda.get_device_name(0)}")
```

**Tanpa GPU**: Training akan lambat (hours → days)
**Dengan GPU**: Training lebih cepat (minutes → hours)

**Alternatif**: Google Colab (free GPU)

---

## 📝 Step 4: Create Dataset Config

Buat file `document_dataset.yaml`:

```yaml
# Dataset paths
path: /path/to/dataset  # root directory
train: images/train
val: images/val
test: images/test

# Classes
names:
  0: text
  1: table
  2: header
  3: footer
  4: image
  5: signature
  6: stamp
  7: form_field
  8: title
  9: list

# Number of classes
nc: 10
```

---

## 🚀 Step 5: Training

### 5.1 Basic Training Script

Buat `train_yolo.py`:

```python
from ultralytics import YOLO

# Load pre-trained model (transfer learning)
model = YOLO('yolo11n.pt')  # nano model (fastest)
# atau: yolo11s.pt (small), yolo11m.pt (medium), yolo11l.pt (large), yolo11x.pt (xlarge)

# Train
results = model.train(
    data='document_dataset.yaml',
    epochs=100,                    # Adjust based on dataset size
    imgsz=640,                     # Image size
    batch=16,                      # Adjust based on GPU memory
    name='document_layout_v1',     # Experiment name
    patience=20,                   # Early stopping
    save=True,
    plots=True,
    
    # Augmentation (penting untuk document variations)
    hsv_h=0.015,                   # Hue augmentation
    hsv_s=0.7,                     # Saturation
    hsv_v=0.4,                     # Value (brightness)
    degrees=10,                    # Rotation
    translate=0.1,                 # Translation
    scale=0.5,                     # Scaling
    shear=5,                       # Shear
    perspective=0.0,               # Perspective
    flipud=0.0,                    # Flip up-down (NO untuk dokumen)
    fliplr=0.5,                    # Flip left-right (OK)
    mosaic=1.0,                    # Mosaic augmentation
    mixup=0.0,                     # Mixup
    copy_paste=0.0                 # Copy-paste
)

print("Training complete!")
print(f"Best model: {results.save_dir}/weights/best.pt")
```

### 5.2 Run Training

```bash
python train_yolo.py
```

**Output**:
```
Epoch    GPU_mem   box_loss   cls_loss   dfl_loss  Instances       Size
  1/100      3.2G      1.234      2.345      1.567        123        640
  2/100      3.2G      1.123      2.234      1.456        123        640
  ...
100/100      3.2G      0.234      0.345      0.267        123        640

Training complete!
Results saved to runs/detect/document_layout_v1/
```

### 5.3 Monitor Training

Training akan create folder:
```
runs/detect/document_layout_v1/
├── weights/
│   ├── best.pt          # Best model
│   └── last.pt          # Last epoch
├── results.png          # Training curves
├── confusion_matrix.png
├── F1_curve.png
└── PR_curve.png
```

**Check `results.png`** untuk:
- Loss curves (should decrease)
- mAP (should increase)
- Precision/Recall

---

## 📊 Step 6: Evaluation

### 6.1 Validate Model

```python
from ultralytics import YOLO

# Load trained model
model = YOLO('runs/detect/document_layout_v1/weights/best.pt')

# Validate
metrics = model.val(data='document_dataset.yaml')

print(f"mAP50: {metrics.box.map50}")
print(f"mAP50-95: {metrics.box.map}")
```

### 6.2 Test on Sample Images

```python
from ultralytics import YOLO
import cv2

model = YOLO('runs/detect/document_layout_v1/weights/best.pt')

# Predict
results = model.predict(
    source='test_image.jpg',
    conf=0.25,              # Confidence threshold
    iou=0.45,               # NMS IoU threshold
    save=True,              # Save results
    show_labels=True,
    show_conf=True
)

# Print detections
for result in results:
    boxes = result.boxes
    for box in boxes:
        cls = int(box.cls[0])
        conf = float(box.conf[0])
        print(f"Detected: {model.names[cls]} ({conf:.2f})")
```

---

## 🔄 Step 7: Integration ke Project

### 7.1 Update YOLO Service

Edit `app/services/yolo_service.py`:

```python
class YOLOService:
    """YOLO-based document layout analysis"""
    
    # Update classes untuk Indonesian documents
    CLASSES = {
        0: 'text',
        1: 'table',
        2: 'header',
        3: 'footer',
        4: 'image',
        5: 'signature',
        6: 'stamp',
        7: 'form_field',
        8: 'title',
        9: 'list'
    }
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize YOLO service
        
        Args:
            model_path: Path to custom YOLO model
        """
        # Use custom model
        if model_path is None:
            model_path = 'models/document_layout_best.pt'
        
        self.model_path = model_path
        self._model = None
        logger.info(f"YOLO Service initialized with model: {model_path}")
```

### 7.2 Save Model ke Project

```bash
# Create models directory
mkdir -p /path/to/text_extraction/models

# Copy trained model
cp runs/detect/document_layout_v1/weights/best.pt \
   /path/to/text_extraction/models/document_layout_best.pt
```

### 7.3 Update Requirements

Add to `requirements.txt`:
```
ultralytics==8.1.0
```

---

## 📈 Step 8: Improve Model

### 8.1 Collect More Data

**Active Learning**:
1. Run model on new documents
2. Find low-confidence predictions
3. Manually correct annotations
4. Retrain with new data

### 8.2 Hyperparameter Tuning

```python
# Try different configurations
configs = [
    {'epochs': 150, 'batch': 16, 'imgsz': 640},
    {'epochs': 200, 'batch': 8, 'imgsz': 1024},
    {'epochs': 100, 'batch': 32, 'imgsz': 416},
]

for config in configs:
    model = YOLO('yolo11n.pt')
    model.train(data='document_dataset.yaml', **config)
```

### 8.3 Data Augmentation

Untuk dokumen low-light, tambahkan augmentation:

```python
# Custom augmentation pipeline
from albumentations import (
    Compose, RandomBrightnessContrast, 
    GaussNoise, Blur, CLAHE
)

augmentation = Compose([
    RandomBrightnessContrast(p=0.5),
    GaussNoise(p=0.3),
    Blur(blur_limit=3, p=0.3),
    CLAHE(p=0.5)
])
```

---

## 🎓 Step 9: Advanced Tips

### 9.1 Class Balancing

Jika ada class yang jarang muncul:
```python
# Oversample rare classes
# Undersample common classes
# Use weighted loss
```

### 9.2 Multi-Scale Training

```python
model.train(
    data='document_dataset.yaml',
    imgsz=[416, 512, 640, 768, 1024],  # Multi-scale
    epochs=100
)
```

### 9.3 Ensemble Models

```python
# Train multiple models
model1 = YOLO('yolo11n.pt').train(...)
model2 = YOLO('yolo11s.pt').train(...)

# Use both for prediction
results1 = model1.predict(image)
results2 = model2.predict(image)

# Combine results (NMS)
combined = combine_predictions(results1, results2)
```

---

## 📚 Resources

### Datasets Publik

1. **PubLayNet**: 360K+ document images
   - https://github.com/ibm-aur-nlp/PubLayNet

2. **DocBank**: 500K+ document pages
   - https://github.com/doc-analysis/DocBank

3. **FUNSD**: Form Understanding dataset
   - https://guillaumejaume.github.io/FUNSD/

### Tools

1. **Roboflow**: Dataset management & annotation
   - https://roboflow.com

2. **LabelImg**: Desktop annotation tool
   - https://github.com/heartexlabs/labelImg

3. **CVAT**: Advanced annotation platform
   - https://github.com/opencv/cvat

### Tutorials

1. **YOLOv11 Official Docs**
   - https://docs.ultralytics.com

2. **Custom Training Guide**
   - https://docs.ultralytics.com/modes/train/

---

## 🚀 Quick Start Script

Buat `quick_train.sh`:

```bash
#!/bin/bash

# 1. Setup
echo "Setting up environment..."
conda create -n yolo-train python=3.10 -y
conda activate yolo-train
pip install ultralytics opencv-python

# 2. Prepare dataset
echo "Preparing dataset..."
python prepare_dataset.py

# 3. Train
echo "Starting training..."
python train_yolo.py

# 4. Evaluate
echo "Evaluating model..."
python evaluate_model.py

echo "Done! Model saved to runs/detect/document_layout_v1/weights/best.pt"
```

---

## ✅ Checklist

- [ ] Kumpulkan 500+ dokumen Indonesia
- [ ] Annotate dengan LabelImg/Roboflow
- [ ] Split dataset (80/15/5)
- [ ] Create dataset.yaml
- [ ] Train YOLOv11 model
- [ ] Evaluate mAP > 0.7
- [ ] Test pada dokumen real
- [ ] Integrate ke project
- [ ] Deploy model

---

## 💡 Pro Tips

1. **Start Small**: Mulai dengan 100 images well-annotated
2. **Transfer Learning**: Selalu start dari pre-trained model
3. **Monitor Overfitting**: Watch val loss vs train loss
4. **Document Specific**: Fokus pada dokumen yang sering dipakai
5. **Iterative**: Train → Test → Collect more data → Retrain

**Estimasi Waktu**:
- Dataset collection: 1-2 minggu
- Annotation: 2-3 minggu (500 images)
- Training: 2-4 jam (dengan GPU)
- Evaluation & tuning: 1 minggu

**Total**: ~1-2 bulan untuk production-ready model

Good luck! 🚀
