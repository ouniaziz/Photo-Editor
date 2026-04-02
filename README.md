# Photo Editor (Flask + OpenCV)

A web-based photo editor built with Flask, OpenCV, NumPy, and Pillow.

It lets you upload images, apply common image-processing operations, view histograms, and save or download processed results.

## Features

- Image upload with file type validation
- Gallery view for uploaded images
- Interactive viewer and processing API
- Operations:
  - Grayscale
  - Thresholding (binary, Otsu, adaptive)
  - Gaussian blur
  - Median blur
  - Normalize
  - Histogram equalization
  - Resize
  - Rotate
  - Flip
  - RGB channel extraction
  - Edge detection (Canny, Sobel, Prewitt)
  - Contour detection
- Histogram data endpoint
- Save processed image to disk
- Download processed image

## Tech Stack

- Python 3.11+
- Flask
- OpenCV (opencv-python-headless)
- NumPy
- Pillow

## Project Structure

```text
Photo-Editor/
  app.py
  main.py
  pyproject.toml
  templates/
  static/
    css/
    js/
    uploads/
    processed/
```

## Getting Started

### 1. Clone

```bash
git clone https://github.com/ouniaziz/Photo-Editor.git
cd Photo-Editor
```

### 2. Create and activate virtual environment

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

Using pip:

```bash
pip install flask flask-sqlalchemy email-validator gunicorn numpy opencv-python-headless pillow psycopg2-binary
```

Or, if you use a pyproject-compatible workflow (for example uv):

```bash
uv sync
```

### 4. Run the app

```bash
python main.py
```

The app runs at:

- http://127.0.0.1:5000

## API Endpoints (Quick Reference)

- `POST /upload` - Upload image
- `GET /gallery` - View gallery
- `GET /viewer/<filename>` - Open image viewer
- `POST /api/process` - Apply processing operation
- `POST /api/save` - Save processed image
- `POST /api/download` - Download processed image
- `GET /api/histogram/<filename>` - Get histogram data

## Notes

- Max upload size is 10 MB.
- Allowed image types: PNG, JPG, JPEG, GIF, BMP, WEBP.
- Uploaded files are stored under `static/uploads/`.
- Saved processed files are stored under `static/processed/`.

## License

No license file is currently included.
If you want, add a `LICENSE` file (for example MIT) before sharing publicly.
