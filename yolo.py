from ultralytics import YOLO

# Tải mô hình YOLOv8
model = YOLO('yolov8n.pt')  # Bắt đầu với mô hình nano đã được huấn luyện trước

# Huấn luyện mô hình
results = model.train(
    data='dataset/data.yaml',  # Đường dẫn đến tệp cấu hình dữ liệu
    epochs=50,                 # Số epoch huấn luyện
    imgsz=640,                 # Kích thước ảnh (điều chỉnh theo tập dữ liệu)
    batch=16,                  # Kích thước batch (điều chỉnh theo bộ nhớ GPU)
    name='license_plate_model',# Tên cho mô hình đã huấn luyện
    device=0,                  # Sử dụng GPU (đặt thành 'cpu' nếu không có GPU)
    patience=10,               # Dừng sớm sau 10 epoch nếu không cải thiện
    lr0=0.01,                  # Tỷ lệ học ban đầu
    optimizer='Adam',          # Bộ tối ưu
    augment=True               # Bật tăng cường dữ liệu
)

# Xuất mô hình đã huấn luyện
model.export(format='pt')  # Lưu dưới dạng .pt
print("Huấn luyện hoàn tất! Mô hình được lưu tại runs/detect/license_plate_model/weights/best.pt")