import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
import re
from PIL import Image, ImageTk
import cv2

import numpy as np
from ultralytics import YOLO
import easyocr

# Đọc dữ liệu từ file CSV
def load_data_from_csv(file_path):
    data = {}
    try:
        df = pd.read_csv(file_path, dtype=str, encoding='utf-8-sig')
        df = df.fillna('')  # Thay NaN bằng chuỗi rỗng

        for _, row in df.iterrows():
            plate_number = str(row['BIEN SO']).strip().upper().replace(" ", "")
            data[plate_number] = {
                'Số theo dõi': row.get('SO THEO DOI', ''),
                'Mã số': row.get('MASO', ''),
                'Biển số': row.get('BIEN SO', ''),
                'Nguồn gốc': row.get('NGUON GOC', ''),
                'Ngày đăng ký': row.get('NGAY DANG KY', ''),
                'Số biển cũ': row.get('SO BIEN CU', ''),
                'Chủ xe máy thi công': row.get('CHU XE MAY THI CONG', ''),
                'Địa chỉ': row.get('DIA CHI', ''),
                'Loại xe': row.get('LOAI XE', ''),
                'L-xe': row.get('L-XE', ''),
                'Nhãn hiệu': row.get('NHAN HIEU', ''),
                'Kiểu xe': row.get('KIEUXE', ''),
                'Năm và nước sản xuất': row.get('NAM VA NUOC SAN XUAT', ''),
                'Năm sản xuất': row.get('NAMSX', ''),
                'Số động cơ': row.get('SO DONG CO', ''),
                'Số khung': row.get('SO KHUNG', ''),
                'Màu sơn': row.get('MAU SON', ''),
                'Công suất động cơ': row.get('CONG SUAT DONG CO', ''),
                'Số chỗ ngồi': row.get('SO CHO NGOI', ''),
                'Trọng lượng toàn bộ': row.get('TRONG LUONG TOAN BO', ''),
                'Kích thước bao ngoài DxRxC': row.get('KICH THUOC BAO NGOAI DxRxC', ''),
                'Số chứng từ hải quan': row.get('SO CHUNG TU HAI QUAN', ''),
                'Tên đồng chủ sở hữu': row.get('TENDONGCHUSOHUU', ''),
                'Dục số': row.get('DUCSO', ''),
                'Số lắc': row.get('SOLAC', ''),
                'Chuyển đi': row.get('CHUYENDI', ''),
                'Chuyển về': row.get('CHUYENVE', ''),
                'Hình thức đăng ký': row.get('HINHTHUCDK', ''),
                'Ghi chú': row.get('GHICHU', ''),
                'Số tờ': row.get('SOTO', ''),
                'Loại hình': row.get('LOAIHINH', ''),
                'Giá trị đến': row.get('GIA-TRI-DEN', ''),
                'Loại biển': row.get('LOAIBIEN', ''),
                'Xóa số': row.get('XOASO', ''),
                'Hiện hành': row.get('HIEN-HANH', ''),
                'Quận': row.get('QUAN', ''),
                'Chuyển xóa': row.get('CHUYEN-XOA', ''),
                'Mã tên': row.get('MATEN', '')
            }
        return data
    except Exception as e:
        print(f"Lỗi khi đọc file CSV: {e}")
        return None

# Tiền xử lý ảnh/frame
def preprocess_image(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    contrast = cv2.convertScaleAbs(blurred, alpha=1.5, beta=0)
    _, thresh = cv2.threshold(contrast, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return thresh

# Nhận diện biển số từ frame sử dụng YOLO và EasyOCR
def recognize_plate_from_frame(frame, model, ocr_reader):
    try:
        # Nhận diện bằng YOLO
        results = model(frame)
        plate_number = ""
        
        for result in results:
            boxes = result.boxes.xyxy.cpu().numpy()
            confidences = result.boxes.conf.cpu().numpy()
            
            for box, conf in zip(boxes, confidences):
                if conf > 0.5:  # Ngưỡng độ tin cậy
                    x1, y1, x2, y2 = map(int, box)
                    plate_img = frame[y1:y2, x1:x2]
                    plate_img = preprocess_image(plate_img)
                    
                    # Nhận diện ký tự bằng EasyOCR
                    ocr_result = ocr_reader.readtext(plate_img, detail=0)
                    plate_text = ''.join(ocr_result).strip().upper()
                    # Chuẩn hóa: giữ chữ cái, số, dấu gạch ngang
                    plate_number = re.sub(r'[^A-Za-z0-9-]', '', plate_text)
                    if plate_number:
                        break
        return plate_number
    except Exception as e:
        print(f"Lỗi OCR: {e}")
        return ""

# Xây dựng giao diện ứng dụng
class LicenseApp:
    def __init__(self, master):
        self.master = master
        self.master.title("Tra cứu biển số xe")
        self.license_data = None
        self.model = YOLO('yolov8n.pt')  # Thay bằng mô hình YOLO đã huấn luyện cho biển số
        self.ocr_reader = easyocr.Reader(['en'])  # Khởi tạo EasyOCR

        # Font hỗ trợ tiếng Việt và ký tự đặc biệt
        self.font = ("Arial", 12)

        # Nút chọn file CSV
        self.btn_load_csv = tk.Button(master, text="Chọn file CSV", command=self.load_csv, font=self.font)
        self.btn_load_csv.grid(row=0, column=0, padx=5, pady=5)

        # Nhập biển số xe
        self.label_entry = tk.Label(master, text="Nhập biển số:", font=self.font)
        self.label_entry.grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.entry_plate = tk.Entry(master, width=30, font=self.font)
        self.entry_plate.grid(row=1, column=1, padx=5, pady=5)

        # Nút tìm kiếm
        self.btn_search = tk.Button(master, text="Tìm kiếm", command=self.on_search, font=self.font)
        self.btn_search.grid(row=1, column=2, padx=5, pady=5)

        # Nút chọn ảnh
        self.btn_browse_image = tk.Button(master, text="Chọn ảnh", command=self.on_browse_image, font=self.font)
        self.btn_browse_image.grid(row=2, column=0, padx=5, pady=5)

        # Nút chọn video
        self.btn_browse_video = tk.Button(master, text="Chọn video", command=self.on_browse_video, font=self.font)
        self.btn_browse_video.grid(row=2, column=1, padx=5, pady=5)

        # Nút dừng video
        self.btn_stop_video = tk.Button(master, text="Dừng video", command=self.stop_video, font=self.font)
        self.btn_stop_video.grid(row=2, column=2, padx=5, pady=5)

        # Khu vực hiển thị kết quả
        self.info_text = tk.Text(master, width=80, height=20, state=tk.DISABLED, font=self.font, wrap=tk.WORD)
        self.info_text.grid(row=3, column=0, columnspan=3, padx=5, pady=5)

        # Label để hiển thị frame video
        self.video_label = tk.Label(master)
        self.video_label.grid(row=4, column=0, columnspan=3, padx=5, pady=5)

        self.cap = None  # Biến lưu video capture
        self.is_processing = False  # Trạng thái xử lý video

    def load_csv(self):
        """Chọn và đọc file CSV"""
        file_path = filedialog.askopenfilename(
            title="Chọn file CSV",
            filetypes=[("CSV Files", "*.csv")]
        )
        if file_path:
            self.license_data = load_data_from_csv(file_path)
            if self.license_data:
                messagebox.showinfo("Thành công", "Đã tải file CSV thành công!")
            else:
                messagebox.showerror("Lỗi", "Không thể đọc file CSV. Vui lòng kiểm tra lại!")

    def on_search(self):
        """Tìm kiếm biển số khi nhập vào"""
        if not self.license_data:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn file CSV trước!")
            return

        plate_number = self.entry_plate.get().strip().upper().replace(" ", "")
        if not plate_number:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập biển số xe hoặc chọn ảnh/video!")
            return
        
        info = self.search_license(plate_number)
        self.show_info(plate_number, info)

    def on_browse_image(self):
        """Nhận diện biển số từ ảnh"""
        if not self.license_data:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn file CSV trước!")
            return

        file_path = filedialog.askopenfilename(
            title="Chọn ảnh biển số",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.tiff")]
        )
        if file_path:
            img = cv2.imread(file_path)
            recognized_text = recognize_plate_from_frame(img, self.model, self.ocr_reader)
            self.entry_plate.delete(0, tk.END)
            self.entry_plate.insert(0, recognized_text)
            info = self.search_license(recognized_text)
            self.show_info(recognized_text, info)

    def on_browse_video(self):
        """Nhận diện biển số từ video"""
        if self.is_processing:
            messagebox.showwarning("Cảnh báo", "Đang xử lý video, vui lòng chờ!")
            return
        if not self.license_data:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn file CSV trước!")
            return

        file_path = filedialog.askopenfilename(
            title="Chọn video",
            filetypes=[("Video Files", "*.mp4 *.avi *.mov")]
        )
        if file_path:
            self.cap = cv2.VideoCapture(file_path)
            self.is_processing = True
            self.process_video()

    def stop_video(self):
        """Dừng xử lý video và giải phóng tài nguyên"""
        if self.is_processing and self.cap:
            self.is_processing = False
            self.cap.release()
            self.cap = None
            self.video_label.config(image='')
            messagebox.showinfo("Thông báo", "Đã dừng xử lý video!")

    def process_video(self):
        """Xử lý video từng frame"""
        if not self.is_processing or not self.cap or not self.cap.isOpened():
            self.is_processing = False
            return
        
        ret, frame = self.cap.read()
        if not ret:
            self.cap.release()
            self.is_processing = False
            self.video_label.config(image='')
            return
        
        # Nhận diện biển số
        plate_number = recognize_plate_from_frame(frame, self.model, self.ocr_reader)
        if plate_number:
            self.entry_plate.delete(0, tk.END)
            self.entry_plate.insert(0, plate_number)
            info = self.search_license(plate_number)
            self.show_info(plate_number, info)
        
        # Hiển thị frame trong giao diện
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        frame = cv2.resize(frame, (320, 240))  # Giảm kích thước để hiển thị
        img = Image.fromarray(frame)
        imgtk = ImageTk.PhotoImage(image=img)
        self.video_label.imgtk = imgtk
        self.video_label.config(image=imgtk)
        
        # Tiếp tục xử lý frame tiếp theo
        self.master.after(33, self.process_video)  # ~30 FPS

    def search_license(self, plate_number):
        """Tra cứu biển số trong dữ liệu"""
        return self.license_data.get(plate_number, None)

    def show_info(self, plate_number, info):
        """Hiển thị kết quả tra cứu"""
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete("1.0", tk.END)
        if info:
            display_str = (
                f"Biển số: {plate_number}\n"
                f"Số theo dõi: {info['Số theo dõi']}\n"
                f"Mã số: {info['Mã số']}\n"
                f"Nguồn gốc: {info['Nguồn gốc']}\n"
                f"Ngày đăng ký: {info['Ngày đăng ký']}\n"
                f"Số biển cũ: {info['Số biển cũ']}\n"
                f"Chủ xe máy thi công: {info['Chủ xe máy thi công']}\n"
                f"Địa chỉ: {info['Địa chỉ']}\n"
                f"Loại xe: {info['Loại xe']}\n"
                f"L-xe: {info['L-xe']}\n"
                f"Nhãn hiệu: {info['Nhãn hiệu']}\n"
                f"Kiểu xe: {info['Kiểu xe']}\n"
                f"Năm và nước sản xuất: {info['Năm và nước sản xuất']}\n"
                f"Năm sản xuất: {info['Năm sản xuất']}\n"
                f"Số động cơ: {info['Số động cơ']}\n"
                f"Số khung: {info['Số khung']}\n"
                f"Màu sơn: {info['Màu sơn']}\n"
                f"Công suất động cơ: {info['Công suất động cơ']}\n"
                f"Số chỗ ngồi: {info['Số chỗ ngồi']}\n"
                f"Trọng lượng toàn bộ: {info['Trọng lượng toàn bộ']}\n"
                f"Kích thước bao ngoài DxRxC: {info['Kích thước bao ngoài DxRxC']}\n"
                f"Số chứng từ hải quan: {info['Số chứng từ hải quan']}\n"
                f"Tên đồng chủ sở hữu: {info['Tên đồng chủ sở hữu']}\n"
                f"Dục số: {info['Dục số']}\n"
                f"Số lắc: {info['Số lắc']}\n"
                f"Chuyển đi: {info['Chuyển đi']}\n"
                f"Chuyển về: {info['Chuyển về']}\n"
                f"Hình thức đăng ký: {info['Hình thức đăng ký']}\n"
                f"Ghi chú: {info['Ghi chú']}\n"
                f"Số tờ: {info['Số tờ']}\n"
                f"Loại hình: {info['Loại hình']}\n"
                f"Giá trị đến: {info['Giá trị đến']}\n"
                f"Loại biển: {info['Loại biển']}\n"
                f"Xóa số: {info['Xóa số']}\n"
                f"Hiện hành: {info['Hiện hành']}\n"
                f"Quận: {info['Quận']}\n"
                f"Chuyển xóa: {info['Chuyển xóa']}\n"
                f"Mã tên:objectif {info['Mã tên']}\n"
            )
        else:
            display_str = f"Không tìm thấy thông tin biển số: {plate_number}"
        
        self.info_text.insert(tk.END, display_str)
        self.info_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    default_csv = "dulieu2.csv"
    root = tk.Tk()
    app = LicenseApp(root)
    app.license_data = load_data_from_csv(default_csv)
    root.mainloop()