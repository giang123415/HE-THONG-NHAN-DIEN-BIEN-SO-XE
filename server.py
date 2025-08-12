from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import numpy as np
import base64
from ultralytics import YOLO
import easyocr
import pandas as pd
import io

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Load models
model = YOLO('yolov8n.pt')
ocr_reader = easyocr.Reader(['en'])

# Load CSV data
def load_data_from_csv(file_path):
    data = {}
    try:
        df = pd.read_csv(file_path, dtype=str, encoding='utf-8-sig')
        df = df.fillna('')
        
        for _, row in df.iterrows():
            plate_number = str(row['BIEN SO']).strip().upper().replace(" ", "")
            data[plate_number] = dict(row)
        return data
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return None

# Load CSV data on startup
license_data = load_data_from_csv('dulieu2.csv')

def preprocess_image(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    contrast = cv2.convertScaleAbs(blurred, alpha=1.5, beta=0)
    _, thresh = cv2.threshold(contrast, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return thresh

def recognize_plate_from_frame(frame):
    try:
        results = model(frame)
        plate_number = ""
        
        for result in results:
            boxes = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()
            
            for box, conf in zip(boxes, confidences):
                if conf > 0.5:
                    x1, y1, x2, y2 = map(int, box)
                    plate_img = frame[y1:y2, x1:x2]
                    plate_img = preprocess_image(plate_img)
                    
                    ocr_result = ocr_reader.readtext(plate_img, detail=0)
                    plate_text = ''.join(ocr_result).strip().upper()
                    plate_number = ''.join(c for c in plate_text if c.isalnum() or c == '-')
                    if plate_number:
                        # Check if plate exists in database
                        if plate_number in license_data:
                            return {"plate": plate_number, "found": True, "info": license_data[plate_number]}
                        return {"plate": plate_number, "found": False}
        
        return {"plate": None}
    except Exception as e:
        print(f"OCR Error: {e}")
        return {"error": str(e)}

@app.route('/api/recognize_plate', methods=['POST'])
def process_frame():
    try:
        # Get image data from request
        data = request.json
        image_data = data['image'].split(',')[1]  # Remove data URL prefix
        image_bytes = base64.b64decode(image_data)
        
        # Convert to OpenCV format
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Process frame
        result = recognize_plate_from_frame(frame)
        return jsonify(result)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='localhost', port=8000)
