"""
Helper script untuk prepare dataset YOLO
Organize images dan create dataset.yaml
"""
import os
import shutil
from pathlib import Path
import random
import yaml

def create_dataset_structure(base_path='dataset'):
    """Create folder structure untuk YOLO dataset"""
    folders = [
        'images/train',
        'images/val',
        'images/test',
        'labels/train',
        'labels/val',
        'labels/test'
    ]
    
    for folder in folders:
        (Path(base_path) / folder).mkdir(parents=True, exist_ok=True)
    
    print(f"✓ Created dataset structure in {base_path}/")

def split_dataset(source_images, source_labels, output_path='dataset', 
                  train_ratio=0.8, val_ratio=0.15, test_ratio=0.05):
    """
    Split dataset into train/val/test
    
    Args:
        source_images: Path to folder with all images
        source_labels: Path to folder with all labels
        output_path: Output dataset path
        train_ratio: Training set ratio (default 0.8)
        val_ratio: Validation set ratio (default 0.15)
        test_ratio: Test set ratio (default 0.05)
    """
    # Get all image files
    image_files = list(Path(source_images).glob('*.jpg')) + \
                  list(Path(source_images).glob('*.png')) + \
                  list(Path(source_images).glob('*.jpeg'))
    
    # Shuffle
    random.shuffle(image_files)
    
    total = len(image_files)
    train_count = int(total * train_ratio)
    val_count = int(total * val_ratio)
    
    # Split
    train_files = image_files[:train_count]
    val_files = image_files[train_count:train_count + val_count]
    test_files = image_files[train_count + val_count:]
    
    print(f"\nDataset split:")
    print(f"  Train: {len(train_files)} images ({train_ratio*100}%)")
    print(f"  Val:   {len(val_files)} images ({val_ratio*100}%)")
    print(f"  Test:  {len(test_files)} images ({test_ratio*100}%)")
    
    # Copy files
    for split_name, files in [('train', train_files), ('val', val_files), ('test', test_files)]:
        for img_file in files:
            # Copy image
            dst_img = Path(output_path) / 'images' / split_name / img_file.name
            shutil.copy2(img_file, dst_img)
            
            # Copy label
            label_file = Path(source_labels) / f"{img_file.stem}.txt"
            if label_file.exists():
                dst_label = Path(output_path) / 'labels' / split_name / label_file.name
                shutil.copy2(label_file, dst_label)
            else:
                print(f"  Warning: No label for {img_file.name}")
    
    print(f"\n✓ Dataset split complete!")

def create_yaml_config(output_path='dataset', classes=None):
    """
    Create dataset.yaml for YOLO training
    
    Args:
        output_path: Dataset path
        classes: List of class names
    """
    if classes is None:
        classes = [
            'text',
            'table',
            'header',
            'footer',
            'image',
            'signature',
            'stamp',
            'form_field',
            'title',
            'list'
        ]
    
    config = {
        'path': str(Path(output_path).absolute()),
        'train': 'images/train',
        'val': 'images/val',
        'test': 'images/test',
        'nc': len(classes),
        'names': {i: name for i, name in enumerate(classes)}
    }
    
    yaml_path = Path(output_path) / 'dataset.yaml'
    with open(yaml_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)
    
    print(f"\n✓ Created {yaml_path}")
    print(f"  Classes: {len(classes)}")
    for i, name in enumerate(classes):
        print(f"    {i}: {name}")

def verify_dataset(dataset_path='dataset'):
    """Verify dataset is ready for training"""
    print("\nVerifying dataset...")
    
    issues = []
    
    # Check structure
    required_folders = [
        'images/train', 'images/val', 'images/test',
        'labels/train', 'labels/val', 'labels/test'
    ]
    
    for folder in required_folders:
        path = Path(dataset_path) / folder
        if not path.exists():
            issues.append(f"Missing folder: {folder}")
        else:
            count = len(list(path.glob('*')))
            print(f"  ✓ {folder}: {count} files")
    
    # Check yaml
    yaml_path = Path(dataset_path) / 'dataset.yaml'
    if not yaml_path.exists():
        issues.append("Missing dataset.yaml")
    else:
        print(f"  ✓ dataset.yaml exists")
    
    # Check for orphan labels
    for split in ['train', 'val', 'test']:
        img_path = Path(dataset_path) / 'images' / split
        label_path = Path(dataset_path) / 'labels' / split
        
        images = {f.stem for f in img_path.glob('*')}
        labels = {f.stem for f in label_path.glob('*.txt')}
        
        orphan_labels = labels - images
        missing_labels = images - labels
        
        if orphan_labels:
            issues.append(f"{split}: {len(orphan_labels)} orphan labels")
        if missing_labels:
            issues.append(f"{split}: {len(missing_labels)} images without labels")
    
    if issues:
        print("\n⚠ Issues found:")
        for issue in issues:
            print(f"  - {issue}")
        return False
    else:
        print("\n✓ Dataset is ready for training!")
        return True

def main():
    """Main function — jalankan langsung setelah anotasi selesai"""
    import argparse
    parser = argparse.ArgumentParser(description='Prepare YOLO dataset')
    parser.add_argument('--images', default='raw_data/images', help='Folder gambar sumber')
    parser.add_argument('--labels', default='raw_data/labels', help='Folder label .txt sumber')
    parser.add_argument('--output', default='dataset', help='Folder output dataset')
    args = parser.parse_args()

    print("="*60)
    print("YOLO Dataset Preparation Tool")
    print("="*60)

    src_images = Path(args.images)
    src_labels = Path(args.labels)

    if not src_images.exists():
        print(f"\n⚠ Folder gambar tidak ditemukan: {src_images}")
        print("  Buat folder dan isi dengan gambar yang sudah dianotasi.")
        print("  Atau jalankan dulu: python scripts/pdf_to_training_images.py")
        return

    img_count = len(list(src_images.glob('*.jpg')) +
                    list(src_images.glob('*.png')) +
                    list(src_images.glob('*.jpeg')))
    lbl_count = len(list(src_labels.glob('*.txt'))) if src_labels.exists() else 0

    print(f"\nGambar ditemukan : {img_count}")
    print(f"Label ditemukan  : {lbl_count}")

    if img_count == 0:
        print("⚠ Tidak ada gambar. Hentikan.")
        return
    if lbl_count == 0:
        print("⚠ Tidak ada label. Anotasi dulu dengan LabelImg atau Roboflow.")
        return

    create_dataset_structure(args.output)
    split_dataset(args.images, args.labels, args.output)
    create_yaml_config(args.output)
    ready = verify_dataset(args.output)

    if ready:
        print(f"\nJalankan training:")
        print(f"  python scripts/train_yolo.py --data {args.output}/dataset.yaml --model n --epochs 100")

if __name__ == '__main__':
    main()
