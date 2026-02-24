# C-Agent Hub - Hướng Dẫn Cài Đặt và Chạy

## Yêu Cầu

- **Node.js** >= 18
- **Python** >= 3.11
- **macOS/Linux** (hướng dẫn này cho macOS)

## Cài Đặt Dependencies

### 1. Cài đặt Python dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Cài đặt Node.js dependencies

```bash
cd ..
npm install
```

## Chạy Ứng Dụng

### Bước 1: Chạy Gemini Proxy (Backend API cho Gemini)

```bash
cd backend

# Với GEMINI_API_KEY của bạn
export GEMINI_API_KEY="AIzaSyAZOeehY7GhziVGxqOK9NppyxhCXA3tJu4"

# Chạy Gemini Proxy trên port 4000
python3 gemini_proxy.py
```

Gemini Proxy sẽ chạy tại: **http://localhost:4000**

### Bước 2: Chạy Open WebUI Backend

Mở terminal mới:

```bash
cd backend

# Cấu hình biến môi trường
export WEBUI_NAME="C-Agent Hub"
export OPENAI_API_BASE_URL="http://localhost:4000/v1"
export OPENAI_API_KEY="sk-1234"

# Chạy backend trên port 8080
python3 -m uvicorn open_webui.main:app --host 0.0.0.0 --port 8080 --reload
```

Backend sẽ chạy tại: **http://localhost:8080**

### Bước 3: Chạy Frontend (Dev Server)

Mở terminal mới:

```bash
cd /Users/tuannvmta98/Documents/VSCode/open-webui

# Chạy Vite dev server trên port 5173
npm run dev
```

Frontend sẽ chạy tại: **http://localhost:5173**

## Truy Cập Ứng Dụng

1. Mở trình duyệt và truy cập: **http://localhost:5173**

2. Đăng nhập với:
   - **Email:** tuannvmta98@gmail.com
   - **Mật khẩu:** admin123

## Cấu Hình Gemini trong C-Agent Hub

1. Đăng nhập vào ứng dụng
2. Vào **Settings** (Cài đặt)
3. Chọn **Models** (Models)
4. Thêm model mới:
   - **Model ID:** `gemini-2.5-flash`
   - **Base URL:** `http://localhost:4000/v1`
   - **API Key:** `sk-1234`

Hoặc có thể sử dụng các model khác:

- `gemini-2.5-pro`
- `gemini-2.0-flash`

## Các Port Sử Dụng

| Service      | Port | URL                   |
| ------------ | ---- | --------------------- |
| Frontend     | 5173 | http://localhost:5173 |
| Backend API  | 8080 | http://localhost:8080 |
| Gemini Proxy | 4000 | http://localhost:4000 |

## Khắc Phục Sự Cố

### Logo không hiển thị

- Đảm bảo file `static/favicon.svg` và `static/splash.svg` tồn tại
- Xóa cache trình duyệt hoặc mở cửa sổ ẩn danh

### Không kết nối được Gemini API

- Kiểm tra Gemini Proxy đang chạy: `curl http://localhost:4000/health`
- Đảm bảo GEMINI_API_KEY đúng

### Lỗi cổng (Port already in use)

- Tìm và kill process đang sử dụng cổng:
  ```bash
  lsof -i :5173  # Frontend
  lsof -i :8080  # Backend
  lsof -i :4000  # Gemini Proxy
  ```

## Tài Khoản Mặc Định

- **Email:** tuannvmta98@gmail.com
- **Mật khẩu:** admin123
- **Vai trò:** Admin

## Lệnh Tắt (Chạy tất cả trong 1 lệnh)

Bạn có thể tạo script để chạy tất cả:

```bash
#!/bin/bash

# Terminal 1: Gemini Proxy
cd /Users/tuannvmta98/Documents/VSCode/open-webui/backend
export GEMINI_API_KEY="AIzaSyAZOeehY7GhziVGxqOK9NppyxhCXA3tJu4"
python3 gemini_proxy.py &

# Terminal 2: Backend
cd /Users/tuannvmta98/Documents/VSCode/open-webui/backend
export WEBUI_NAME="C-Agent Hub"
export OPENAI_API_BASE_URL="http://localhost:4000/v1"
export OPENAI_API_KEY="sk-1234"
python3 -m uvicorn open_webui.main:app --host 0.0.0.0 --port 8080 --reload &

# Terminal 3: Frontend
cd /Users/tuannvmta98/Documents/VSCode/open-webui
npm run dev
```
