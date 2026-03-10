# Quick Start: YOLO Training

## 🚀 Cara Cepat Mulai Training

### 1. Persiapan (5 menit)

```bash
# Install dependencies
pip install ultralytics opencv-python pyyaml

# Create folders
mkdir -p raw_data/images raw_data/labels
```

### 2. Kumpulkan Data

**Taruh files di:**
- `raw_data/images/` - Semua gambar dokumen (.jpg, .png)
- `raw_data/labels/` - Semua label YOLO (.txt)

**Format label** (`doc001.txt`):
```
0 0.5 0.3 0.8 0.1    # class_id center_x center_y width height
1 0.5 0.6 0.9 0.3
```

### 3. Prepare Dataset

```bash
python scripts/prepare_dataset.py
```

Atau manual:
```python
from scripts.prepare_dataset import *

# Create structure
create_dataset_structure('dataset')

# Split data (80/15/5)
split_dataset(
    source_images='raw_data/images',
    source_labels='raw_data/labels',
    output_path='dataset'
)

# Create config
classes = ['text', 'table', 'header', 'footer', 'image', 
           'signature', 'stamp', 'form_field']
create_yaml_config('dataset', classes=classes)

# Verify
verify_dataset('dataset')
```

### 4. Train Model

**Basic:**
```bash
python scripts/train_yolo.py --data dataset/dataset.yaml --epochs 100
```

**Advanced:**
```bash
python scripts/train_yolo.py \
    --data dataset/dataset.yaml \
    --model s \
    --epochs 150 \
    --batch 16 \
    --img-size 640 \
    --name doc_layout_v1
```

**Parameters:**
- `--model`: n (fastest), s, m, l, x (most accurate)
- `--epochs`: 50-200 (more = better, but diminishing returns)
- `--batch`: 8, 16, 32 (higher = faster, needs more GPU memory)
- `--img-size`: 416, 640, 1024 (higher = more accurate, slower)

### 5. Monitor Training

Training akan create:
```
runs/detect/doc_layout_v1/
├── weights/
│   ├── best.pt       ← Use this!
│   └── last.pt
├── results.png       ← Check this!
├── confusion_matrix.png
└── results.csv
```

**Check `results.png`:**
- Loss should decrease
- mAP should increase
- If not, train longer or get more data

### 6. Evaluate

```bash
python scripts/train_yolo.py \
    --eval runs/detect/doc_layout_v1/weights/best.pt \
    --data dataset/dataset.yaml
```

**Good metrics:**
- mAP50 > 0.7 (70%)
- mAP50-95 > 0.5 (50%)

### 7. Test

```bash
python scripts/train_yolo.py \
    --eval runs/detect/doc_layout_v1/weights/best.pt \
    --test test_image.jpg
```

### 8. Use in Project

```bash
# Copy model
mkdir -p models
cp runs/detect/doc_layout_v1/weights/best.pt models/document_layout.pt

# Update code
# Model will auto-load from models/document_layout.pt
```

---

## 📊 Dataset Requirements

**Minimum:**
- 100 images (untuk testing)
- 500 images (untuk production)
- 1000+ images (untuk best results)

**Quality > Quantity:**
- 500 well-annotated > 2000 poorly annotated

**Diversity:**
- ✅ Different document types
- ✅ Different quality (HD, low-res)
- ✅ Different lighting (bright, dark)
- ✅ Different angles (straight, tilted)

---

## 🎯 Class Recommendations

**Minimal (5 classes):**
```python
['text', 'table', 'image', 'header', 'footer']
```

**Standard (8 classes):**
```python
['text', 'table', 'image', 'header', 'footer', 
 'signature', 'stamp', 'form_field']
```

**Extended (12 classes):**
```python
['text', 'table', 'image', 'header', 'footer',
 'signature', 'stamp', 'form_field', 'title',
 'list', 'checkbox', 'barcode']
```

---

## ⚡ Quick Tips

1. **Start Small**: 100 images → train → test → collect more
2. **Use GPU**: Colab free GPU if you don't have one
3. **Monitor**: Watch results.png, stop if overfitting
4. **Augment**: Training script has good defaults
5. **Iterate**: Train → Test → Fix annotations → Retrain

---

## 🐛 Troubleshooting

**Error: CUDA out of memory**
```bash
# Reduce batch size
python scripts/train_yolo.py --batch 8
```

**Error: No labels found**
```bash
# Check labels are in correct format
# Verify with: python scripts/prepare_dataset.py
```

**Low mAP (<0.5)**
- Get more data
- Check annotation quality
- Train longer
- Use larger model (--model m)

**Overfitting (train loss << val loss)**
- Get more data
- Reduce epochs
- Add more augmentation

---

## 📚 Example Workflow

```bash
# Day 1: Collect 100 images, annotate
# Day 2: Train first model
python scripts/prepare_dataset.py
python scripts/train_yolo.py --epochs 50

# Day 3: Test, find issues
python scripts/train_yolo.py --eval runs/.../best.pt --test test.jpg

# Day 4-7: Collect 400 more images, annotate
# Day 8: Train better model
python scripts/train_yolo.py --epochs 100 --model s

# Day 9: Deploy
cp runs/.../best.pt models/document_layout.pt
```

---

## 🎓 Learning Resources

**Video Tutorials:**
- YOLOv11 Training: https://www.youtube.com/watch?v=wuZtUMEiKWY
- Custom Dataset: https://www.youtube.com/watch?v=gRAyOPjQ9_s

**Documentation:**
- Ultralytics Docs: https://docs.ultralytics.com
- Training Tips: https://docs.ultralytics.com/guides/

**Tools:**
- Roboflow (annotation): https://roboflow.com
- Google Colab (free GPU): https://colab.research.google.com

---

## ✅ Checklist

- [ ] Install ultralytics
- [ ] Collect 100+ images
- [ ] Annotate with LabelImg/Roboflow
- [ ] Run prepare_dataset.py
- [ ] Run train_yolo.py
- [ ] Check results.png
- [ ] Evaluate mAP
- [ ] Test on real images
- [ ] Deploy to project

**Good luck! 🚀**
