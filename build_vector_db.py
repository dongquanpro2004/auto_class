import os
import pickle
import numpy as np
import pandas as pd
import faiss
from sentence_transformers import SentenceTransformer

def build_database():
    print("⏳ Đang tải mô hình Embedding...")
    model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
    
    # Định nghĩa đường dẫn
    data_path = 'D:\Tự fill class\data\ICD_Code.xlsx'
    vector_dir = 'vector_store'
    index_path = os.path.join(vector_dir, 'faiss_index.bin')
    mapping_path = os.path.join(vector_dir, 'icd_mapping.pkl')
    
    os.makedirs(vector_dir, exist_ok=True)
    
    print("⏳ Đang đọc file Excel dữ liệu gốc...")
    # Bỏ qua 4 dòng đầu theo cấu trúc file của Bộ Y tế
    df = pd.read_excel(data_path, skiprows=4)
    
    # FIX LỖI Ở ĐÂY: Bắt cột theo đúng vị trí thay vì gọi tên để tránh lỗi dấu cách ẩn trong Excel
    col_ma = df.columns[1]  # Lấy cột số 2 (Mã)
    col_ten = df.columns[2] # Lấy cột số 3 (Tên bệnh)
    
    # Đổi tên cột
    df = df.rename(columns={col_ma: 'icd_code', col_ten: 'icd_name'})
    df = df.dropna(subset=['icd_code', 'icd_name'])
    df['icd_name'] = df['icd_name'].astype(str)
    
    # Lưu lại mapping giữa index và thông tin bệnh để tra cứu ngược
    icd_mapping = df[['icd_code', 'icd_name']].to_dict('records')
    
    print(f"🚀 Bắt đầu ép vector cho {len(df)} dòng dữ liệu (Quá trình này có thể mất vài phút)...")
    embeddings = model.encode(df['icd_name'].tolist(), show_progress_bar=True)
    embeddings = np.array(embeddings).astype('float32')
    
    print("💾 Đang lưu Vector vào database FAISS...")
    dimension = embeddings.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)
    
    # Ghi file nhị phân xuống ổ cứng
    faiss.write_index(index, index_path)
    with open(mapping_path, 'wb') as f:
        pickle.dump(icd_mapping, f)
        
    print("✅ Đã hoàn tất việc xây dựng Vector Database! Bạn có thể chạy app.py được rồi.")

if __name__ == "__main__":
    build_database()