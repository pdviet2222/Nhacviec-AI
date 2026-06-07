import requests
from datetime import datetime

# Mặc định lấy thời tiết Hà Nội
LATITUDE = 21.0285
LONGITUDE = 105.8542

# Danh sách từ khóa để nhận diện công việc ngoài trời
OUTDOOR_KEYWORDS = ['ngoài trời', 'đi dạo', 'chạy bộ', 'thể thao', 'cà phê', 'đi chợ', 'mua sắm', 'đá bóng', 'du lịch', 'dã ngoại', 'gặp khách', 'chụp ảnh']

def get_weather_forecast(user_tasks=None):
    """
    Lấy thông tin thời tiết hiện tại từ Open-Meteo API và đưa ra gợi ý dựa trên công việc của user.
    """
    url = f"https://api.open-meteo.com/v1/forecast?latitude={LATITUDE}&longitude={LONGITUDE}&current_weather=true&timezone=Asia/Bangkok"
    
    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        current = data.get('current_weather', {})
        weathercode = current.get('weathercode', 0)
        temperature = current.get('temperature', 0)
        
        condition = "Trời quang mây tạnh"
        suggestion = "Thời tiết đẹp, lý tưởng cho các hoạt động ngoài trời!"
        icon = "☀️"
        is_bad_weather = False
        
        if weathercode in [1, 2, 3]:
            condition = "Nhiều mây"
            suggestion = "Trời râm mát, thích hợp làm việc hoặc ra ngoài."
            icon = "☁️"
        elif weathercode in [45, 48]:
            condition = "Có sương mù"
            suggestion = "Tầm nhìn hạn chế, hãy cẩn thận khi lái xe."
            icon = "🌫️"
            is_bad_weather = True
        elif 51 <= weathercode <= 67 or 80 <= weathercode <= 82:
            condition = "Có mưa"
            suggestion = "Trời có mưa, nhớ mang theo ô hoặc áo mưa bạn nhé!"
            icon = "🌧️"
            is_bad_weather = True
        elif 71 <= weathercode <= 77 or 85 <= weathercode <= 86:
            condition = "Có tuyết"
            suggestion = "Trời rất lạnh, hãy mặc thật ấm."
            icon = "❄️"
            is_bad_weather = True
        elif 95 <= weathercode <= 99:
            condition = "Có dông bão"
            suggestion = "Thời tiết xấu, nên ở trong nhà và hạn chế ra ngoài."
            icon = "⛈️"
            is_bad_weather = True
            
        # Logic liên kết thời tiết với danh sách công việc
        if user_tasks:
            # Tìm các công việc có thể là ngoài trời
            outdoor_tasks = []
            for task in user_tasks:
                if task.status in ['pending', 'in_progress']:
                    title = task.title.lower()
                    desc = (task.description or "").lower()
                    if any(kw in title or kw in desc for kw in OUTDOOR_KEYWORDS):
                        outdoor_tasks.append(task.title)
                        
            if outdoor_tasks:
                tasks_str = ", ".join([f"'{t}'" for t in outdoor_tasks])
                if is_bad_weather:
                    suggestion = f"{condition}. Bạn có công việc {tasks_str} có vẻ cần hoạt động ngoài trời. Hãy cân nhắc dời lịch hoặc mang theo đồ che chắn nhé!"
                else:
                    suggestion = f"{condition} rất ủng hộ bạn! Hãy tận dụng thời tiết này để hoàn thành {tasks_str} nhé."

        return {
            "temperature": temperature,
            "condition": condition,
            "suggestion": suggestion,
            "icon": icon,
            "error": None
        }
        
    except Exception as e:
        print(f"Lỗi API thời tiết: {e}")
        return {
            "error": "Không thể kết nối API thời tiết."
        }
