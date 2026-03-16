"""
Ekstrak halaman PDF menjadi gambar untuk anotasi training YOLO.

Usage:
    python scripts/pdf_to_training_images.py --input path/to/pdfs/ --output raw_data/images/
    python scripts/pdf_to_training_images.py --input doc.pdf --output raw_data/images/
"""
import argparse
from pathlib import Path
import cv2
import numpy as np

try:
    from pdf2image import convert_from_path
except ImportError:
    raise SystemExit("Jalankan: pip install pdf2image")


def pdf_to_images(pdf_path: Path, output_dir: Path, dpi: int = 150, prefix: str = "") -> list:
    """Konversi satu PDF ke gambar PNG per halaman."""
    output_dir.mkdir(parents=True, exist_ok=True)
    pages = convert_from_path(str(pdf_path), dpi=dpi)
    saved = []
    stem = prefix + pdf_path.stem
    for i, pil_img in enumerate(pages):
        img = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
        name = f"{stem}_page{i+1:03d}.jpg"
        out_path = output_dir / name
        cv2.imwrite(str(out_path), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
        saved.append(out_path)
        print(f"  saved: {out_path}")
    return saved


def main():
    parser = argparse.ArgumentParser(description='PDF → gambar training YOLO')
    parser.add_argument('--input', required=True,
                        help='File PDF atau folder berisi PDF')
    parser.add_argument('--output', default='raw_data/images',
                        help='Folder output gambar (default: raw_data/images)')
    parser.add_argument('--dpi', type=int, default=150,
                        help='DPI render (default: 150 — cukup untuk anotasi, hemat disk)')
    args = parser.parse_args()

    input_path = Path(args.input)
    output_dir = Path(args.output)

    if input_path.is_file() and input_path.suffix.lower() == '.pdf':
        pdfs = [input_path]
    elif input_path.is_dir():
        pdfs = sorted(input_path.glob('**/*.pdf'))
    else:
        raise SystemExit(f"Input tidak valid: {input_path}")

    if not pdfs:
        raise SystemExit("Tidak ada file PDF ditemukan.")

    total = 0
    for pdf in pdfs:
        print(f"\n[{pdf.name}]")
        imgs = pdf_to_images(pdf, output_dir, dpi=args.dpi)
        total += len(imgs)

    print(f"\n✓ Total {total} gambar disimpan ke: {output_dir}")
    print(f"\nLangkah selanjutnya:")
    print(f"  1. Buka folder {output_dir} di annotation tool (lihat README YOLO_TRAINING_GUIDE.md)")
    print(f"  2. Anotasi setiap gambar dengan class: text, table, header, footer, image, signature, stamp, form_field, title, list")
    print(f"  3. Simpan label .txt ke: raw_data/labels/")
    print(f"  4. Jalankan: python scripts/prepare_dataset.py")
    print(f"  5. Jalankan: python scripts/train_yolo.py")


if __name__ == '__main__':
    main()
