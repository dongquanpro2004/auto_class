import os
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

class ICDCodePredictor:
    def __init__(self, vector_dir='vector_store'):
        # Vẫn cần load mô hình để ép vector cho câu truy vấn của bác sĩ
        self.model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        
        index_path = os.path.join(vector_dir, 'faiss_index.bin')
        mapping_path = os.path.join(vector_dir, 'icd_mapping.pkl')
        
        # Kiểm tra xem đã chạy file build_vector_db.py chưa
        if not os.path.exists(index_path) or not os.path.exists(mapping_path):
            raise FileNotFoundError("Không tìm thấy Vector Database. Vui lòng chạy file 'build_vector_db.py' trước!")
            
        # Nạp trực tiếp FAISS index từ ổ cứng vào RAM (siêu nhanh)
        self.index = faiss.read_index(index_path)
        with open(mapping_path, 'rb') as f:
            self.icd_mapping = pickle.load(f)

    def predict(self, illness_text: str) -> str:
        """Dự đoán mã ICD cho text chẩn đoán"""
        if not illness_text: return ""
        
        # Ép vector đoạn text đầu vào của người dùng để đi so sánh
        query_vector = self.model.encode([illness_text]).astype('float32')
        
        # Tìm kiếm độ tương đồng
        D, I = self.index.search(query_vector, k=1)
        
        best_match_idx = I[0][0]
        match_data = self.icd_mapping[best_match_idx]
        
        return f"{match_data['icd_code']} - {match_data['icd_name']}"