import re

def clean_and_split_illness(text: str) -> list:
    """
    Hàm này nhận vào một chuỗi chẩn đoán thô, làm sạch nhiễu và tách thành danh sách các bệnh.
    """
    if not isinstance(text, str) or not text.strip():
        return []

    # Loại bỏ các mẫu giá tiền (VD: 500.000Đ, 500k, 500.000 VNĐ) để Vector không bị nhiễu bởi con số
    # Dùng Regex tìm các số đi kèm chữ Đ, K, VNĐ (không phân biệt hoa thường) và thay bằng chuỗi rỗng
    text_no_price = re.sub(r'\d+[\.,]?\d*\s*(đ|k|vnđ)\b', '', text, flags=re.IGNORECASE)
    
    # Loại bỏ các dấu câu thừa thãi ở đầu/cuối chuỗi hoặc khoảng trắng kép do việc xóa giá tiền để lại
    text_clean = re.sub(r'\s+', ' ', text_no_price).strip()

    # Tách các chẩn đoán gộp (VD: "VIÊM MŨI + VIÊM HỌNG" hoặc "VIÊM MŨI / GERD") thành mảng riêng biệt
    # Dùng Regex split theo dấu cộng (+) hoặc gạch chéo (/), giúp model dự đoán từng bệnh một sẽ chính xác hơn
    raw_diseases = re.split(r'\s*[\+/]\s*', text_clean)

    # Lọc bỏ các phần tử rỗng (nếu có) sau khi split và trả về danh sách các bệnh đã được tách
    return [d.strip() for d in raw_diseases if d.strip()]