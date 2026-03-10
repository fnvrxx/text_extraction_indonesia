"""
Training script untuk YOLO model
Dengan monitoring dan best practices
"""
from ultralytics import YOLO
import torch
from pathlib import Path
import yaml

def check_gpu():
    """Check GPU availability"""
    if torch.cuda.is_available():
        print(f"✓ GPU available: {torch.cuda.get_device_name(0)}")
        print(f"  Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
        return True
    else:
        print("⚠ No GPU detected. Training will be slower.")
        print("  Consider using Google Colab for free GPU")
        return False

def train_model(
    data_yaml='dataset/dataset.yaml',
    model_size='n',  # n, s, m, l, x
    epochs=100,
    batch_size=16,
    img_size=640,
    experiment_name='document_layout',
    resume=False
):
    """
    Train YOLO model
    
    Args:
        data_yaml: Path to dataset.yaml
        model_size: Model size (n=nano, s=small, m=medium, l=large, x=xlarge)
        epochs: Number of training epochs
        batch_size: Batch size (adjust based on GPU memory)
        img_size: Input image size
        experiment_name: Name for this training run
        resume: Resume from last checkpoint
    """
    print("="*60)
    print(f"Training YOLOv11{model_size} for Document Layout Detection")
    print("="*60)
    
    # Check GPU
    has_gpu = check_gpu()
    
    # Load model
    model_path = f'yolo11{model_size}.pt'
    print(f"\nLoading model: {model_path}")
    model = YOLO(model_path)
    
    # Verify dataset
    print(f"\nDataset: {data_yaml}")
    if not Path(data_yaml).exists():
        raise FileNotFoundError(f"Dataset config not found: {data_yaml}")
    
    with open(data_yaml, 'r') as f:
        data_config = yaml.safe_load(f)
    print(f"  Classes: {data_config['nc']}")
    print(f"  Names: {list(data_config['names'].values())}")
    
    # Training parameters
    print(f"\nTraining parameters:")
    print(f"  Epochs: {epochs}")
    print(f"  Batch size: {batch_size}")
    print(f"  Image size: {img_size}")
    print(f"  Device: {'GPU' if has_gpu else 'CPU'}")
    
    # Train
    print(f"\nStarting training...")
    print("="*60)
    
    results = model.train(
        data=data_yaml,
        epochs=epochs,
        imgsz=img_size,
        batch=batch_size,
        name=experiment_name,
        
        # Optimization
        patience=20,              # Early stopping
        save=True,                # Save checkpoints
        save_period=10,           # Save every N epochs
        cache=False,              # Cache images (use if enough RAM)
        device=0 if has_gpu else 'cpu',
        
        # Visualization
        plots=True,               # Save plots
        
        # Augmentation (optimized for documents)
        hsv_h=0.015,             # Hue
        hsv_s=0.7,               # Saturation
        hsv_v=0.4,               # Value/brightness
        degrees=10,              # Rotation (±10°)
        translate=0.1,           # Translation
        scale=0.5,               # Scale
        shear=5,                 # Shear
        perspective=0.0,         # Perspective (0 for documents)
        flipud=0.0,              # No vertical flip for documents
        fliplr=0.5,              # 50% horizontal flip
        mosaic=1.0,              # Mosaic augmentation
        mixup=0.0,               # No mixup for documents
        copy_paste=0.0,          # No copy-paste
        
        # Resume
        resume=resume
    )
    
    print("\n" + "="*60)
    print("Training Complete!")
    print("="*60)
    
    # Results
    save_dir = Path(results.save_dir)
    print(f"\nResults saved to: {save_dir}")
    print(f"  Best model: {save_dir}/weights/best.pt")
    print(f"  Last model: {save_dir}/weights/last.pt")
    print(f"  Metrics: {save_dir}/results.csv")
    print(f"  Plots: {save_dir}/results.png")
    
    return results

def evaluate_model(model_path, data_yaml='dataset/dataset.yaml'):
    """Evaluate trained model"""
    print("\n" + "="*60)
    print("Evaluating Model")
    print("="*60)
    
    model = YOLO(model_path)
    metrics = model.val(data=data_yaml)
    
    print(f"\nMetrics:")
    print(f"  mAP50: {metrics.box.map50:.4f}")
    print(f"  mAP50-95: {metrics.box.map:.4f}")
    print(f"  Precision: {metrics.box.mp:.4f}")
    print(f"  Recall: {metrics.box.mr:.4f}")
    
    return metrics

def test_model(model_path, test_image):
    """Test model on single image"""
    print(f"\nTesting on: {test_image}")
    
    model = YOLO(model_path)
    results = model.predict(
        source=test_image,
        conf=0.25,
        save=True,
        show_labels=True,
        show_conf=True
    )
    
    # Print detections
    for result in results:
        boxes = result.boxes
        print(f"\nDetected {len(boxes)} objects:")
        for box in boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            print(f"  - {model.names[cls]}: {conf:.2f}")
    
    return results

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Train YOLO for document layout')
    parser.add_argument('--data', default='dataset/dataset.yaml', help='Path to dataset.yaml')
    parser.add_argument('--model', default='n', choices=['n', 's', 'm', 'l', 'x'], 
                       help='Model size')
    parser.add_argument('--epochs', type=int, default=100, help='Number of epochs')
    parser.add_argument('--batch', type=int, default=16, help='Batch size')
    parser.add_argument('--img-size', type=int, default=640, help='Image size')
    parser.add_argument('--name', default='document_layout', help='Experiment name')
    parser.add_argument('--resume', action='store_true', help='Resume training')
    parser.add_argument('--eval', help='Evaluate model (provide model path)')
    parser.add_argument('--test', help='Test model on image (provide image path)')
    
    args = parser.parse_args()
    
    if args.eval and args.test:
        # Test mode: evaluate model on single image
        test_model(args.eval, args.test)
    elif args.eval:
        # Evaluate mode
        evaluate_model(args.eval, args.data)
    elif args.test:
        print("Error: --eval (model path) required with --test")
    else:
        # Training mode
        train_model(
            data_yaml=args.data,
            model_size=args.model,
            epochs=args.epochs,
            batch_size=args.batch,
            img_size=args.img_size,
            experiment_name=args.name,
            resume=args.resume
        )
