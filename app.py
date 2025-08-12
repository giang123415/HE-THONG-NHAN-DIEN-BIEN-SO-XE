from flask import Flask, render_template, request, jsonify
import os
# (Các import khác giữ nguyên)

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Khởi tạo dữ liệu mặc định
DEFAULT_CSV = 'dulieu2.csv'
license_data = None

# Đọc file CSV mặc định khi khởi động
def initialize_data():
    global license_data
    if os.path.exists(DEFAULT_CSV):
        license_data = load_data_from_csv(DEFAULT_CSV)
        print("Loaded default CSV data")
    else:
        print("Default CSV file not found")

# (Các hàm load_data_from_csv, preprocess_image, recognize_text_from_image giữ nguyên)

# Route trang chủ
@app.route('/')
def index():
    return render_template('index.html')

# (Các route khác giữ nguyên)

if __name__ == '__main__':
    initialize_data()  # Gọi hàm khởi tạo dữ liệu
    app.run(debug=True)