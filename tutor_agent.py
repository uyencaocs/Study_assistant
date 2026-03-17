# tutor_agent.py
from config import client

def ask_knowledge(question):
    """Hỏi đáp kiến thức với AI, có xử lý lỗi."""
    if client is None:
        return "⚠️ Chưa cấu hình API key. Vui lòng đặt biến môi trường OPENAI_API_KEY."

    try:
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Bạn là một trợ lý học tập, luôn giải thích rõ ràng và dễ hiểu cho sinh viên."},
                {"role": "user", "content": question}
            ]
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"❌ Lỗi khi gọi API: {str(e)}"
