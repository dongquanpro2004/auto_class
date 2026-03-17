import pandas as pd
from engine.text_cleaner import clean_and_split_illness

def process_excel(file, predictor, text_column='Illness'):
    """Đọc file Excel/CSV, dự đoán và trả về DataFrame đã thêm cột ICD."""
    # Kiểm tra đuôi file để dùng hàm đọc pandas tương ứng
    if file.name.endswith('.csv'):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)

    # Nếu file tải lên không có cột 'Illness' như dự kiến, ném lỗi để app Streamlit hiển thị cho người dùng
    if text_column not in df.columns:
        raise ValueError(f"File không có cột '{text_column}'. Vui lòng đổi tên cột chứa chẩn đoán thành '{text_column}'.")

    predictions = []
    # Duyệt qua từng dòng trong cột chẩn đoán để xử lý
    for raw_text in df[text_column]:
        if pd.isna(raw_text):
            predictions.append("")
            continue
            
        # Gọi hàm tiền xử lý để lọc giá tiền và tách các bệnh gộp (VD: Viêm mũi + Viêm họng -> ['Viêm mũi', 'Viêm họng'])
        split_diseases = clean_and_split_illness(str(raw_text))
        
        # List comprehension: Duyệt qua từng bệnh đã tách, đưa vào model FAISS dự đoán mã ICD
        icd_results = [predictor.predict(disease) for disease in split_diseases]
        
        # Gộp các kết quả dự đoán lại bằng dấu ' | ' và lưu vào mảng
        predictions.append(" | ".join(icd_results))

    # Tạo một cột mới 'Predicted_ICD' ghép ngay bên cạnh dữ liệu gốc
    df['Predicted_ICD'] = predictions
    return df