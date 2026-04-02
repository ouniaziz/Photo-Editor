import os
import uuid
import base64
import logging
from io import BytesIO
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, send_file
from werkzeug.utils import secure_filename
from werkzeug.middleware.proxy_fix import ProxyFix
import cv2
import numpy as np
from PIL import Image

logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = "aziz-super-secret-key-123" 
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

UPLOAD_FOLDER = 'static/uploads'
PROCESSED_FOLDER = 'static/processed'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'}
MAX_FILE_SIZE = 10 * 1024 * 1024

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PROCESSED_FOLDER'] = PROCESSED_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def get_uploaded_images():
    images = []
    if os.path.exists(UPLOAD_FOLDER):
        for filename in os.listdir(UPLOAD_FOLDER):
            if allowed_file(filename):
                images.append({
                    'filename': filename,
                    'path': f'/static/uploads/{filename}'
                })
    return sorted(images, key=lambda x: x['filename'])


def numpy_to_base64(img_array, format='PNG'):
    if len(img_array.shape) == 2:
        img = Image.fromarray(img_array, mode='L')
    else:
        img_rgb = cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(img_rgb)
    
    buffer = BytesIO()
    img.save(buffer, format=format)
    buffer.seek(0)
    return base64.b64encode(buffer.getvalue()).decode('utf-8')


def load_image(filename):
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    return cv2.imread(filepath)


def apply_grayscale(img):
    if len(img.shape) == 3:
        return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    return img


def apply_threshold(img, threshold_type='binary', threshold_value=127, block_size=11, c_value=2):
    gray = apply_grayscale(img) if len(img.shape) == 3 else img
    
    if threshold_type == 'binary':
        _, result = cv2.threshold(gray, threshold_value, 255, cv2.THRESH_BINARY)
    elif threshold_type == 'otsu':
        _, result = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    elif threshold_type == 'adaptive':
        block_size = block_size if block_size % 2 == 1 else block_size + 1
        result = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                                        cv2.THRESH_BINARY, block_size, c_value)
    else:
        _, result = cv2.threshold(gray, threshold_value, 255, cv2.THRESH_BINARY)
    
    return result


def apply_gaussian_blur(img, kernel_size=5):
    kernel_size = kernel_size if kernel_size % 2 == 1 else kernel_size + 1
    return cv2.GaussianBlur(img, (kernel_size, kernel_size), 0)


def apply_median_blur(img, kernel_size=5):
    kernel_size = kernel_size if kernel_size % 2 == 1 else kernel_size + 1
    return cv2.medianBlur(img, kernel_size)


def apply_normalize(img):
    normalized = img.astype(np.float32) / 255.0
    result = (normalized * 255).astype(np.uint8)
    return result


def apply_histogram_equalization(img):
    if len(img.shape) == 3:
        img_yuv = cv2.cvtColor(img, cv2.COLOR_BGR2YUV)
        img_yuv[:, :, 0] = cv2.equalizeHist(img_yuv[:, :, 0])
        return cv2.cvtColor(img_yuv, cv2.COLOR_YUV2BGR)
    else:
        return cv2.equalizeHist(img)


def apply_resize(img, scale_percent):
    width = int(img.shape[1] * scale_percent / 100)
    height = int(img.shape[0] * scale_percent / 100)
    return cv2.resize(img, (width, height), interpolation=cv2.INTER_AREA)


def apply_rotate(img, angle):
    h, w = img.shape[:2]
    center = (w // 2, h // 2)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    
    cos = np.abs(matrix[0, 0])
    sin = np.abs(matrix[0, 1])
    new_w = int((h * sin) + (w * cos))
    new_h = int((h * cos) + (w * sin))
    
    matrix[0, 2] += (new_w / 2) - center[0]
    matrix[1, 2] += (new_h / 2) - center[1]
    
    return cv2.warpAffine(img, matrix, (new_w, new_h))


def apply_flip(img, direction):
    if direction == 'horizontal':
        return cv2.flip(img, 1)
    elif direction == 'vertical':
        return cv2.flip(img, 0)
    return img


def extract_channel(img, channel):
    if len(img.shape) != 3:
        return img
    
    result = np.zeros_like(img)
    if channel == 'red':
        result[:, :, 2] = img[:, :, 2]
    elif channel == 'green':
        result[:, :, 1] = img[:, :, 1]
    elif channel == 'blue':
        result[:, :, 0] = img[:, :, 0]
    return result


def apply_canny_edge(img, low_threshold=50, high_threshold=150):
    gray = apply_grayscale(img) if len(img.shape) == 3 else img
    return cv2.Canny(gray, low_threshold, high_threshold)


def apply_sobel_edge(img):
    gray = apply_grayscale(img) if len(img.shape) == 3 else img
    sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
    sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
    magnitude = np.sqrt(sobelx**2 + sobely**2)
    return np.uint8(np.clip(magnitude, 0, 255))


def apply_prewitt_edge(img):
    gray = apply_grayscale(img) if len(img.shape) == 3 else img
    kernelx = np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]])
    kernely = np.array([[1, 1, 1], [0, 0, 0], [-1, -1, -1]])
    prewittx = cv2.filter2D(gray, cv2.CV_64F, kernelx)
    prewitty = cv2.filter2D(gray, cv2.CV_64F, kernely)
    magnitude = np.sqrt(prewittx**2 + prewitty**2)
    return np.uint8(np.clip(magnitude, 0, 255))


def detect_contours(img):
    gray = apply_grayscale(img) if len(img.shape) == 3 else img
    _, thresh = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if len(img.shape) == 2:
        result = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    else:
        result = img.copy()
    
    cv2.drawContours(result, contours, -1, (0, 255, 0), 2)
    return result


def calculate_histogram(img):
    histograms = {}
    if len(img.shape) == 3:
        colors = ['blue', 'green', 'red']
        for i, color in enumerate(colors):
            hist = cv2.calcHist([img], [i], None, [256], [0, 256])
            histograms[color] = hist.flatten().tolist()
    else:
        hist = cv2.calcHist([img], [0], None, [256], [0, 256])
        histograms['gray'] = hist.flatten().tolist()
    
    return histograms


@app.route('/')
def index():
    images = get_uploaded_images()
    return render_template('index.html', images=images)


@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('index'))
    
    if not file.filename or not allowed_file(file.filename):
        flash('Invalid file type. Allowed: JPG, PNG, GIF, BMP, WEBP', 'error')
        return redirect(url_for('index'))
    
    filename = secure_filename(str(file.filename))
    name, ext = os.path.splitext(filename)
    unique_filename = f"{name}_{uuid.uuid4().hex[:8]}{ext}"
    
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    file.save(filepath)
    
    flash('Image uploaded successfully!', 'success')
    return redirect(url_for('index'))


@app.route('/gallery')
def gallery():
    images = get_uploaded_images()
    return render_template('gallery.html', images=images)


@app.route('/delete/<filename>', methods=['POST'])
def delete_image(filename):
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    if os.path.exists(filepath):
        os.remove(filepath)
        flash('Image deleted successfully!', 'success')
    else:
        flash('Image not found', 'error')
    return redirect(url_for('gallery'))


@app.route('/viewer/<filename>')
def viewer(filename):
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    if not os.path.exists(filepath):
        flash('Image not found', 'error')
        return redirect(url_for('gallery'))
    
    session['current_image'] = filename
    session['history'] = []
    session['redo_stack'] = []
    
    return render_template('viewer.html', filename=filename)


@app.route('/api/process', methods=['POST'])
def process_image():
    data = request.get_json()
    filename = data.get('filename')
    operation = data.get('operation')
    params = data.get('params', {})
    save_to_history = data.get('save_to_history', False)
    
    if not filename:
        return jsonify({'error': 'No filename provided'}), 400
    
    img = load_image(filename)
    if img is None:
        return jsonify({'error': 'Could not load image'}), 400
    
    try:
        if operation == 'grayscale':
            result = apply_grayscale(img)
        elif operation == 'threshold':
            result = apply_threshold(
                img, 
                params.get('type', 'binary'),
                params.get('value', 127),
                params.get('block_size', 11),
                params.get('c_value', 2)
            )
        elif operation == 'gaussian_blur':
            result = apply_gaussian_blur(img, params.get('kernel_size', 5))
        elif operation == 'median_blur':
            result = apply_median_blur(img, params.get('kernel_size', 5))
        elif operation == 'normalize':
            result = apply_normalize(img)
        elif operation == 'histogram_eq':
            result = apply_histogram_equalization(img)
        elif operation == 'resize':
            result = apply_resize(img, params.get('scale', 100))
        elif operation == 'rotate':
            result = apply_rotate(img, params.get('angle', 0))
        elif operation == 'flip':
            result = apply_flip(img, params.get('direction', 'horizontal'))
        elif operation == 'channel':
            result = extract_channel(img, params.get('channel', 'red'))
        elif operation == 'canny':
            result = apply_canny_edge(
                img,
                params.get('low_threshold', 50),
                params.get('high_threshold', 150)
            )
        elif operation == 'sobel':
            result = apply_sobel_edge(img)
        elif operation == 'prewitt':
            result = apply_prewitt_edge(img)
        elif operation == 'contours':
            result = detect_contours(img)
        elif operation == 'original':
            result = img
        else:
            return jsonify({'error': f'Unknown operation: {operation}'}), 400
        
        base64_img = numpy_to_base64(result)
        
        histogram = calculate_histogram(result)
        
        return jsonify({
            'success': True,
            'image': f'data:image/png;base64,{base64_img}',
            'histogram': histogram
        })
        
    except Exception as e:
        logging.error(f"Error processing image: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/save', methods=['POST'])
def save_processed():
    data = request.get_json()
    image_data = data.get('image')
    original_filename = data.get('original_filename')
    
    if not image_data:
        return jsonify({'error': 'No image data provided'}), 400
    
    try:
        header, encoded = image_data.split(',', 1)
        image_bytes = base64.b64decode(encoded)
        
        name, ext = os.path.splitext(original_filename)
        new_filename = f"{name}_processed_{uuid.uuid4().hex[:8]}.png"
        filepath = os.path.join(PROCESSED_FOLDER, new_filename)
        
        with open(filepath, 'wb') as f:
            f.write(image_bytes)
        
        return jsonify({
            'success': True,
            'filename': new_filename,
            'path': f'/static/processed/{new_filename}'
        })
        
    except Exception as e:
        logging.error(f"Error saving image: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/download', methods=['POST'])
def download_image():
    data = request.get_json()
    image_data = data.get('image')
    
    if not image_data:
        return jsonify({'error': 'No image data provided'}), 400
    
    try:
        header, encoded = image_data.split(',', 1)
        image_bytes = base64.b64decode(encoded)
        
        return send_file(
            BytesIO(image_bytes),
            mimetype='image/png',
            as_attachment=True,
            download_name='processed_image.png'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/histogram/<filename>')
def get_histogram(filename):
    img = load_image(filename)
    if img is None:
        return jsonify({'error': 'Could not load image'}), 400
    
    histogram = calculate_histogram(img)
    return jsonify({'success': True, 'histogram': histogram})


@app.errorhandler(413)
def too_large(e):
    flash('File is too large. Maximum size is 10MB.', 'error')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
