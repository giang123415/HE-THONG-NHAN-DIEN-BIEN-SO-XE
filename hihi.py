import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pytesseract
from PIL import Image
import pandas as pd
import re

# Đọc dữ liệu từ file dulieu2.csv vào dictionary
def load_data_from_csv(file_path):
    data = {}
    try:
        df = pd.read_csv(file_path, dtype=str, encoding='utf-8-sig')
        df = df.fillna('')  # Xử lý giá trị NaN thành chuỗi rỗng

        for _, row in df.iterrows():
            # Chuẩn hóa biển số: giữ nguyên dấu gạch ngang, xóa khoảng trắng thừa
            plate_number = row['BIEN SO'].strip().upper()
            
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
    except Exception as e:
        messagebox.showerror("Lỗi", f"Lỗi khi đọc file CSV: {e}")
    return data

# OCR để nhận dạng biển số từ ảnh, giữ dấu gạch ngang
def recognize_text_from_image(image_path):
    try:
        img = Image.open(image_path)
        # Sử dụng cấu hình Tesseract để cải thiện nhận dạng biển số
        custom_config = r'--oem 3 --psm 6 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-'
        text = pytesseract.image_to_string(img, config=custom_config)
        # Chuẩn hóa: giữ chữ cái, số và dấu gạch ngang, xóa ký tự khác
        plate_number = re.sub(r'[^A-Za-z0-9-]', '', text.strip().upper())
        return plate_number
    except Exception as e:
        messagebox.showerror("Lỗi OCR", str(e))
        return ""

class LicenseApp:
    def __init__(self, master, license_data):
        self.master = master
        self.master.title("Tra cứu Biển Số Xe")
        self.license_data = license_data

        tk.Label(master, text="Nhập biển số xe:").grid(row=0, column=0, padx=5, pady=5)
        self.entry_plate = tk.Entry(master, width=30)
        self.entry_plate.grid(row=0, column=1, padx=5, pady=5)
        
        self.btn_search = tk.Button(master, text="Tìm kiếm", command=self.on_search)
        self.btn_search.grid(row=0, column=2, padx=5, pady=5)
        
        self.btn_browse = tk.Button(master, text="Chọn ảnh", command=self.on_browse)
        self.btn_browse.grid(row=1, column=0, padx=5, pady=5)
        
        # Sử dụng Text widget thay vì Treeview để hiển thị nhiều thông tin hơn
        self.info_text = tk.Text(master, width=80, height=20, state=tk.DISABLED, font=("Arial", 10))
        self.info_text.grid(row=2, column=0, columnspan=3, padx=5, pady=5)
    
    def on_search(self):
        plate_number = self.entry_plate.get().strip().upper()
        if not plate_number:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập biển số xe!")
            return
        info = self.search_license(plate_number)
        self.show_info(info)
    
    def on_browse(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.tiff")])
        if file_path:
            recognized_text = recognize_text_from_image(file_path)
            self.entry_plate.delete(0, tk.END)
            self.entry_plate.insert(0, recognized_text)
            info = self.search_license(recognized_text)
            self.show_info(info)
    
    def search_license(self, plate_number):
        return self.license_data.get(plate_number, None)
    
    def show_info(self, info):
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete("1.0", tk.END)
        if info:
            display_str = (
                f"Biển số: {info['Biển số']}\n"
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
                f"Mã tên: {info['Mã tên']}\n"
            )
            self.info_text.insert(tk.END, display_str)
        else:
            self.info_text.insert(tk.END, "Không tìm thấy thông tin!")
        self.info_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    CSV_FILE_PATH = "dulieu2.csv"
    license_data = load_data_from_csv(CSV_FILE_PATH)
    root = tk.Tk()
    app = LicenseApp(root, license_data)
    root.mainloop()