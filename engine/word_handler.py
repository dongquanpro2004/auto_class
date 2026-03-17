from docx import Document
import io

def process_word(file, predictor):
    """Đọc file Word, tìm các đoạn có chẩn đoán, nối mã ICD vào và trả về file byte."""
    doc = Document(file)
    
    # Duyệt qua từng đoạn văn (paragraph) trong file Word
    for para in doc.paragraphs:
        text = para.text.strip()
        # Dùng một heuristic đơn giản: Nếu đoạn văn bắt đầu bằng chữ "Chẩn đoán:" hoặc "Kết luận:" thì mới xử lý
        if text.lower().startswith("chẩn đoán:") or text.lower().startswith("kết luận:"):
            # Lấy phần nội dung bệnh nằm sau dấu hai chấm
            illness_content = text.split(":", 1)[1].strip()
            if illness_content:
                # Gọi model dự đoán mã ICD cho nội dung bệnh đó
                icd_result = predictor.predict(illness_content)
                # Ghi đè thẳng vào file Word gốc, thêm đoạn [ICD: ...] in đậm đằng sau text cũ
                run = para.add_run(f" [{icd_result}]")
                run.bold = True
                run.font.color.rgb = docx.shared.RGBColor(255, 0, 0) # Bôi đỏ mã ICD cho bác sĩ dễ nhìn

    # Lưu file Word đã chỉnh sửa vào một bộ nhớ đệm (BytesIO) thay vì lưu xuống ổ cứng để tối ưu tốc độ và dọn rác dễ dàng
    byte_io = io.BytesIO()
    doc.save(byte_io)
    byte_io.seek(0)
    return byte_io