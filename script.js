// Global variable to store license plate data
let licenseData = {};

// Load CSV file when the page loads
document.addEventListener('DOMContentLoaded', () => {
    loadCsvData();
});

// Function to load and parse dulieu2.csv
function loadCsvData() {
    Papa.parse('dulieu2.csv', {
        download: true,
        header: true,
        skipEmptyLines: true,
        complete: function(results) {
            licenseData = {};
            results.data.forEach(row => {
                // Standardize license plate: keep hyphen, remove extra spaces
                const plateNumber = row['BIEN SO'] ? row['BIEN SO'].trim().toUpperCase() : '';
                if (plateNumber) {
                    licenseData[plateNumber] = {
                        'Số theo dõi': row['SO THEO DOI'] || '',
                        'Mã số': row['MASO'] || '',
                        'Biển số': row['BIEN SO'] || '',
                        'Nguồn gốc': row['NGUON GOC'] || '',
                        'Ngày đăng ký': row['NGAY DANG KY'] || '',
                        'Số biển cũ': row['SO BIEN CU'] || '',
                        'Chủ xe máy thi công': row['CHU XE MAY THI CONG'] || '',
                        'Địa chỉ': row['DIA CHI'] || '',
                        'Loại xe': row['LOAI XE'] || '',
                        'L-xe': row['L-XE'] || '',
                        'Nhãn hiệu': row['NHAN HIEU'] || '',
                        'Kiểu xe': row['KIEUXE'] || '',
                        'Năm và nước sản xuất': row['NAM VA NUOC SAN XUAT'] || '',
                        'Năm sản xuất': row['NAMSX'] || '',
                        'Số động cơ': row['SO DONG CO'] || '',
                        'Số khung': row['SO KHUNG'] || '',
                        'Màu sơn': row['MAU SON'] || '',
                        'Công suất động cơ': row['CONG SUAT DONG CO'] || '',
                        'Số chỗ ngồi': row['SO CHO NGOI'] || '',
                        'Trọng lượng toàn bộ': row['TRONG LUONG TOAN BO'] || '',
                        'Kích thước bao ngoài DxRxC': row['KICH THUOC BAO NGOAI DxRxC'] || '',
                        'Số chứng từ hải quan': row['SO CHUNG TU HAI QUAN'] || '',
                        'Tên đồng chủ sở hữu': row['TENDONGCHUSOHUU'] || '',
                        'Dục số': row['DUCSO'] || '',
                        'Số lắc': row['SOLAC'] || '',
                        'Chuyển đi': row['CHUYENDI'] || '',
                        'Chuyển về': row['CHUYENVE'] || '',
                        'Hình thức đăng ký': row['HINHTHUCDK'] || '',
                        'Ghi chú': row['GHICHU'] || '',
                        'Số tờ': row['SOTO'] || '',
                        'Loại hình': row['LOAIHINH'] || '',
                        'Giá trị đến': row['GIA-TRI-DEN'] || '',
                        'Loại biển': row['LOAIBIEN'] || '',
                        'Xóa số': row['XOASO'] || '',
                        'Hiện hành': row['HIEN-HANH'] || '',
                        'Quận': row['QUAN'] || '',
                        'Chuyển xóa': row['CHUYEN-XOA'] || '',
                        'Mã tên': row['MATEN'] || ''
                    };
                }
            });
            console.log('CSV loaded successfully');
            displayResult(''); // Initialize result display
        },
        error: function(error) {
            alert('Lỗi khi đọc file CSV: ' + error.message);
        }
    });
}

// Function to search license plate
function searchPlate() {
    const plateInput = document.getElementById('plate-input').value.trim().toUpperCase();
    if (!plateInput) {
        alert('Vui lòng nhập biển số xe!');
        return;
    }
    displayResult(plateInput);
}

// Function to process uploaded image
function processImage() {
    const imageInput = document.getElementById('image-input');
    if (!imageInput.files || !imageInput.files[0]) {
        alert('Vui lòng chọn một ảnh!');
        return;
    }

    showLoading(true);
    const file = imageInput.files[0];
    Tesseract.recognize(
        file,
        'eng',
        {
            tessedit_char_whitelist: 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-',
            psm: 6
        }
    ).then(({ data: { text } }) => {
        // Standardize: keep letters, numbers, hyphen
        const plateNumber = text.replace(/[^A-Za-z0-9-]/g, '').trim().toUpperCase();
        document.getElementById('plate-input').value = plateNumber;
        displayResult(plateNumber);
        showLoading(false);
    }).catch(err => {
        alert('Lỗi OCR: ' + err.message);
        showLoading(false);
    });
}

// Function to display search result
function displayResult(plateNumber) {
    const resultDiv = document.getElementById('result');
    const resultSection = document.getElementById('result-section');
    resultSection.classList.add('animate-slide-up');
    
    if (!plateNumber) {
        resultDiv.classList.add('empty');
        resultDiv.innerHTML = '<p>Nhập biển số hoặc tải ảnh để tra cứu</p>';
        return;
    }

    const info = licenseData[plateNumber];
    resultDiv.classList.remove('empty');
    if (info) {
        resultDiv.innerHTML = `
            <div class="result-item"><strong>Biển số:</strong> <span>${info['Biển số']}</span></div>
            <div class="result-item"><strong>Số theo dõi:</strong> <span>${info['Số theo dõi']}</span></div>
            <div class="result-item"><strong>Mã số:</strong> <span>${info['Mã số']}</span></div>
            <div class="result-item"><strong>Nguồn gốc:</strong> <span>${info['Nguồn gốc']}</span></div>
            <div class="result-item"><strong>Ngày đăng ký:</strong> <span>${info['Ngày đăng ký']}</span></div>
            <div class="result-item"><strong>Số biển cũ:</strong> <span>${info['Số biển cũ']}</span></div>
            <div class="result-item"><strong>Chủ xe máy thi công:</strong> <span>${info['Chủ xe máy thi công']}</span></div>
            <div class="result-item"><strong>Địa chỉ:</strong> <span>${info['Địa chỉ']}</span></div>
            <div class="result-item"><strong>Loại xe:</strong> <span>${info['Loại xe']}</span></div>
            <div class="result-item"><strong>L-xe:</strong> <span>${info['L-xe']}</span></div>
            <div class="result-item"><strong>Nhãn hiệu:</strong> <span>${info['Nhãn hiệu']}</span></div>
            <div class="result-item"><strong>Kiểu xe:</strong> <span>${info['Kiểu xe']}</span></div>
            <div class="result-item"><strong>Năm và nước sản xuất:</strong> <span>${info['Năm và nước sản xuất']}</span></div>
            <div class="result-item"><strong>Năm sản xuất:</strong> <span>${info['Năm sản xuất']}</span></div>
            <div class="result-item"><strong>Số động cơ:</strong> <span>${info['Số động cơ']}</span></div>
            <div class="result-item"><strong>Số khung:</strong> <span>${info['Số khung']}</span></div>
            <div class="result-item"><strong>Màu sơn:</strong> <span>${info['Màu sơn']}</span></div>
            <div class="result-item"><strong>Công suất động cơ:</strong> <span>${info['Công suất động cơ']}</span></div>
            <div class="result-item"><strong>Số chỗ ngồi:</strong> <span>${info['Số chỗ ngồi']}</span></div>
            <div class="result-item"><strong>Trọng lượng toàn bộ:</strong> <span>${info['Trọng lượng toàn bộ']}</span></div>
            <div class="result-item"><strong>Kích thước bao ngoài DxRxC:</strong> <span>${info['Kích thước bao ngoài DxRxC']}</span></div>
            <div class="result-item"><strong>Số chứng từ hải quan:</strong> <span>${info['Số chứng từ hải quan']}</span></div>
            <div class="result-item"><strong>Tên đồng chủ sở hữu:</strong> <span>${info['Tên đồng chủ sở hữu']}</span></div>
            <div class="result-item"><strong>Dục số:</strong> <span>${info['Dục số']}</span></div>
            <div class="result-item"><strong>Số lắc:</strong> <span>${info['Số lắc']}</span></div>
            <div class="result-item"><strong>Chuyển đi:</strong> <span>${info['Chuyển đi']}</span></div>
            <div class="result-item"><strong>Chuyển về:</strong> <span>${info['Chuyển về']}</span></div>
            <div class="result-item"><strong>Hình thức đăng ký:</strong> <span>${info['Hình thức đăng ký']}</span></div>
            <div class="result-item"><strong>Ghi chú:</strong> <span>${info['Ghi chú']}</span></div>
            <div class="result-item"><strong>Số tờ:</strong> <span>${info['Số tờ']}</span></div>
            <div class="result-item"><strong>Loại hình:</strong> <span>${info['Loại hình']}</span></div>
            <div class="result-item"><strong>Giá trị đến:</strong> <span>${info['Giá trị đến']}</span></div>
            <div class="result-item"><strong>Loại biển:</strong> <span>${info['Loại biển']}</span></div>
            <div class="result-item"><strong>Xóa số:</strong> <span>${info['Xóa số']}</span></div>
            <div class="result-item"><strong>Hiện hành:</strong> <span>${info['Hiện hành']}</span></div>
            <div class="result-item"><strong>Quận:</strong> <span>${info['Quận']}</span></div>
            <div class="result-item"><strong>Chuyển xóa:</strong> <span>${info['Chuyển xóa']}</span></div>
            <div class="result-item"><strong>Mã tên:</strong> <span>${info['Mã tên']}</span></div>
        `;
    } else {
        resultDiv.classList.add('empty');
        resultDiv.innerHTML = `<p>Không tìm thấy thông tin biển số: ${plateNumber}</p>`;
    }
}

// Function to show/hide loading overlay
function showLoading(show) {
    const overlay = document.getElementById('loading-overlay');
    overlay.classList.toggle('active', show);
}