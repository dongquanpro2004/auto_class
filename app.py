import streamlit as st
import io
from engine.ai_search import ICDCodePredictor
from engine.excel_handler import process_excel
from engine.word_handler import process_word

st.set_page_config(page_title="Hệ thống Gán mã ICD-10 Tự động", layout="wide")

# Hàm load_model kết hợp với st.cache_resource để Streamlit chỉ khởi tạo model 1 lần duy nhất, không bị load lại khi người dùng click nút
@st.cache_resource
def load_model():
    return ICDCodePredictor()

st.title("⚕️ Hệ thống Gán mã ICD-10 Tự động")
st.write("Tải lên file dữ liệu bệnh án (Excel, CSV, Word). Hệ thống sẽ chạy offline để gán mã.")

try:
    with st.spinner("Đang khởi tạo AI Engine và Vector Database..."):
        predictor = load_model()
    st.success("✅ Hệ thống AI đã sẵn sàng!")
except Exception as e:
    st.error(f"❌ Lỗi khởi tạo hệ thống: {str(e)}")
    st.stop()

uploaded_file = st.file_uploader("Chọn file (.xlsx, .csv, .docx)", type=['xlsx', 'csv', 'docx'])

if uploaded_file is not None:
    file_ext = uploaded_file.name.split('.')[-1]
    
    if st.button("Bắt đầu xử lý"):
        with st.spinner("Đang xử lý dữ liệu, vui lòng đợi..."):
            try:
                # Xử lý theo luồng Excel/CSV
                if file_ext in ['xlsx', 'csv']:
                    result_df = process_excel(uploaded_file, predictor)
                    st.dataframe(result_df) # Hiển thị preview cho người dùng xem trước
                    
                    # Xuất ngược lại ra Excel vào bộ nhớ đệm để tạo nút tải xuống
                    output = io.BytesIO()
                    with pd.ExcelWriter(output, engine='openpyxl') as writer:
                        result_df.to_excel(writer, index=False)
                    output.seek(0)
                    
                    st.download_button("⬇️ Tải file kết quả (Excel)", data=output, file_name=f"ICD_Done_{uploaded_file.name}")
                
                # Xử lý theo luồng Word
                elif file_ext == 'docx':
                    output_doc = process_word(uploaded_file, predictor)
                    st.success("Xử lý file Word thành công!")
                    st.download_button("⬇️ Tải file kết quả (Word)", data=output_doc, file_name=f"ICD_Done_{uploaded_file.name}")
                    
            except Exception as e:
                # Bắt lỗi triệt để trong quá trình chạy xử lý file
                st.error(f"❌ Quá trình xử lý thất bại. Lỗi: {str(e)}")