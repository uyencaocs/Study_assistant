# planner.py
from config import client

def generate_plan(goal, days=7):
    """Tạo kế hoạch học tập bằng AI hoặc fallback tĩnh."""
    if client is None:

        return [f"Ngày {i+1}: Ôn tập chủ đề {i+1} của {goal}" for i in range(days)]

    try:
        prompt = (
            f"Hãy tạo một kế hoạch học tập chi tiết về '{goal}' trong {days} ngày. "
            f"Mỗi ngày một dòng, bắt đầu bằng 'Ngày X:'. "
            f"Kế hoạch phải thực tế, từ cơ bản đến nâng cao."
        )
        response = client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "Bạn là một trợ lý lập kế hoạch học tập chuyên nghiệp."},
                {"role": "user", "content": prompt}
            ]
        )
        content = response.choices[0].message.content.strip()

        plan = [line.strip() for line in content.split("\n") if line.strip()]
        return plan if plan else [f"Ngày {i+1}: Ôn tập chủ đề {i+1} của {goal}" for i in range(days)]
    except Exception:
   
        return [f"Ngày {i+1}: Ôn tập chủ đề {i+1} của {goal}" for i in range(days)]
