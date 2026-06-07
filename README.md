# Nhacviec-AI - Phần mềm Quản lý Lịch trình Thông minh

Dự án ứng dụng web quản lý công việc (Task Management) tích hợp Trợ lý ảo AI và API Thời tiết thông minh. Hệ thống được viết bằng Python (Flask) với giao diện người dùng hiện đại, hỗ trợ quản lý đa trạng thái và cảnh báo công việc quá hạn.

## 🚀 Tính năng nổi bật
- **Hệ thống Tài khoản riêng biệt:** Quản lý đăng nhập, đăng ký bảo mật mã hóa bằng Werkzeug.
- **Bảng Điều khiển (Dashboard):** Thống kê và theo dõi biểu đồ tỷ lệ hoàn thành công việc.
- **Quản lý Công việc Đa trạng thái:** CRUD công việc theo các trạng thái: Chưa làm, Đang làm, Hoàn thành, Quá hạn.
- **Trợ lý Chatbot AI:** Tích hợp Popup AI có thể phân tích tiến độ hiện tại để trò chuyện và nhắc nhở.
- **Gợi ý Thời tiết Thông minh:** Tự động bắt từ khóa các công việc ngoài trời và cảnh báo người dùng dựa trên thời tiết thực tế từ Open-Meteo API.

---

## 💻 Hướng dẫn chạy dự án trên máy khác

Để chạy ứng dụng này trên một máy tính mới, hãy làm theo các bước sau:

### Bước 1: Yêu cầu hệ thống
- Máy tính đã cài đặt **Python 3.8** trở lên.
- Đã cài đặt **Git**.

### Bước 2: Clone (Tải) mã nguồn về máy
Mở Terminal (hoặc Command Prompt / PowerShell) và chạy lệnh:
```bash
git clone git@github.com:pdviet2222/Nhacviec-AI.git
cd Nhacviec-AI
```
*(Nếu bạn chưa thiết lập SSH Key trên máy mới, bạn có thể clone qua HTTPS bằng lệnh: `git clone https://github.com/pdviet2222/Nhacviec-AI.git`)*

### Bước 3: Tạo môi trường ảo (Khuyên dùng)
Việc tạo môi trường ảo giúp cài đặt thư viện độc lập, không ảnh hưởng đến hệ thống máy.
**Trên Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```
**Trên macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Bước 4: Cài đặt các thư viện phụ thuộc
Cài đặt toàn bộ thư viện cần thiết thông qua file `requirements.txt`:
```bash
pip install -r requirements.txt
```

### Bước 5: Chạy ứng dụng
Khởi động máy chủ Flask:
```bash
python app.py
```
Máy chủ sẽ bắt đầu chạy. Bạn hãy mở trình duyệt web lên và truy cập vào địa chỉ:
👉 **http://127.0.0.1:5000** (hoặc http://localhost:5000)

**Lưu ý:**
- Vì file cơ sở dữ liệu (`schedule.db`) đã được đưa vào `.gitignore` để bảo mật thông tin tài khoản của bạn, nên trên máy mới hệ thống sẽ **tự động khởi tạo một cơ sở dữ liệu trống hoàn toàn mới** trong lần đầu tiên bạn chạy `app.py`. Bạn có thể tạo tài khoản mới ngay trên giao diện web để trải nghiệm.
