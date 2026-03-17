import fitz  # PyMuPDF
from openai import OpenAI
from pydantic import BaseModel
from typing import List
import json
import logging

# Configure logging for better debugging and error tracking
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class StudyStep(BaseModel):
    week: str
    topic: str
    learning_objective: str

class SyllabusPlan(BaseModel):
    subject_name: str
    total_weeks: int
    roadmap: List[StudyStep]

def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Trích xuất văn bản từ nội dung file PDF.
    Nhận bytes trực tiếp từ Streamlit getvalue() để tránh ghi file ra disk.
    """
    try:
        # Open PDF from bytes
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        logger.error(f"Lỗi khi trích xuất PDF: {str(e)}")
        raise ValueError("Không thể đọc nội dung file PDF. Vui lòng kiểm tra lại định dạng file.")

def crack_syllabus(pdf_text: str, api_key: str) -> dict:
    """
    Gửi nội dung Syllabus cho OpenAI để bóc tách thành định dạng JSON có cấu trúc.
    """
    if not api_key:
        raise ValueError("Thiếu API Key của OpenAI.")

    client = OpenAI(api_key=api_key)
    
    # We will slice the text to a reasonable chunk size to avoid context window limits and save costs
    # ~25000 characters is roughly 6000-8000 tokens, safe for most models like gpt-4o-mini
    sliced_text = pdf_text[:25000]

    prompt = f"""
    Bạn là một chuyên gia phân tích đào tạo. Hãy đọc nội dung Syllabus sau và chuyển nó thành một lộ trình học tập chi tiết.
    Yêu cầu:
    1. Trích xuất tên môn học và tổng số tuần học.
    2. Chia lộ trình theo từng tuần.
    3. Định dạng trả về: DUY NHẤT một mã JSON theo cấu trúc nghiêm ngặt sau:
    {{
        "subject_name": "Tên môn",
        "total_weeks": số_tuần,
        "roadmap": [
            {{"week": "Tuần 1", "topic": "Chủ đề học", "learning_objective": "Mục tiêu cần đạt"}},
            ...
        ]
    }}
    
    Nội dung Syllabus để phân tích:
    {sliced_text}
    """

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini", # Using mini model for cost efficiency, can be switched to gpt-4o for complex PDFs
            messages=[
                {"role": "system", "content": "Bạn là một hệ thống trích xuất thông tin structured data chính xác."},
                {"role": "user", "content": prompt}
            ],
            response_format={ "type": "json_object" },
            temperature=0.1 # Low temperature for more deterministic standard JSON outputs
        )
        
        # Parse the JSON string from the response into a python dictionary
        result_json_str = response.choices[0].message.content
        result_dict = json.loads(result_json_str)
        
        # Verify it matches our Pydantic model (Optional but highly recommended)
        validated_data = SyllabusPlan(**result_dict)
        return validated_data.model_dump()
        
    except json.JSONDecodeError as e:
        logger.error(f"Lỗi Parse JSON: {str(e)}")
        raise ValueError("AI không trả về định dạng JSON hợp lệ.")
    except Exception as e:
        logger.error(f"Lỗi khi gọi API OpenAI: {str(e)}")
        raise Exception(f"Lỗi giao tiếp với AI: {str(e)}")
