# main.py
import streamlit as st
from planner import generate_plan
from tutor_agent import ask_knowledge
from utils import save_progress, load_progress
from config import client, API_KEY
from engine import extract_text_from_pdf, crack_syllabus
from datetime import datetime
import pandas as pd


st.set_page_config(
    page_title="📚 AI Study Assistant",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Global ── */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
        color: #1f2937; /* Default text color: dark gray/black */
    }

    /* Override Streamlit's default dark mode text colors elements */
    .stMarkdown p, .stMarkdown li, .stMarkdown span {
        color: #1f2937 !important;
    }

    .stApp {
        background: linear-gradient(135deg, #fff0f5 0%, #ffe4e1 100%); /* White-pink gradient */
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #fff0f5 100%);
        border-right: 1px solid rgba(255,182,193,0.3);
    }

    section[data-testid="stSidebar"] .stMarkdown h1,
    section[data-testid="stSidebar"] .stMarkdown h2,
    section[data-testid="stSidebar"] .stMarkdown h3 {
        color: #db2777 !important; /* Pink heading */
    }

    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] label {
        color: #4b5563 !important;
    }

    /* ── Hero Header ── */
    .hero-header {
        background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 99%, #fecfef 100%);
        border-radius: 20px;
        padding: 2.5rem 2rem;
        margin-bottom: 2rem;
        text-align: center;
        position: relative;
        overflow: hidden;
        box-shadow: 0 10px 30px rgba(255, 154, 158, 0.2);
    }
    .hero-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.4) 0%, transparent 60%);
        animation: shimmer 6s ease-in-out infinite;
    }
    @keyframes shimmer {
        0%, 100% { transform: translate(-10%, -10%); }
        50% { transform: translate(10%, 10%); }
    }
    .hero-header h1 {
        color: #9d174d; /* Deep pink text */
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        text-shadow: 0 2px 4px rgba(255,255,255,0.5);
        position: relative;
        z-index: 1;
    }
    .hero-header p {
        color: #be185d;
        font-size: 1.05rem;
        margin-top: 0.5rem;
        font-weight: 500;
        position: relative;
        z-index: 1;
    }

    /* ── Glassmorphism Card ── */
    .glass-card {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 182, 193, 0.5);
        border-radius: 16px;
        padding: 1.8rem;
        margin-bottom: 1.2rem;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 8px 32px rgba(219, 39, 119, 0.1);
    }
    .glass-card:hover {
        border-color: rgba(255, 154, 158, 0.8);
        box-shadow: 0 12px 40px rgba(219, 39, 119, 0.15);
        transform: translateY(-2px);
    }
    .glass-card h3 {
        color: #db2777 !important;
        font-weight: 700;
        margin-bottom: 1rem;
        font-size: 1.15rem;
    }

    /* ── Metric Cards ── */
    .metric-row {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        flex: 1;
        background: rgba(255,255,255,0.8);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255,182,193,0.5);
        border-radius: 14px;
        padding: 1.3rem;
        text-align: center;
        transition: all 0.3s ease;
    }
    .metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 8px 25px rgba(255,154,158,0.3);
    }
    .metric-card .metric-icon {
        font-size: 1.8rem;
        margin-bottom: 0.3rem;
    }
    .metric-card .metric-value {
        font-size: 1.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #db2777, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .metric-card .metric-label {
        color: #6b7280;
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin-top: 0.2rem;
    }

    /* ── Progress Bar ── */
    .progress-container {
        background: rgba(255,192,203,0.3);
        border-radius: 10px;
        height: 10px;
        margin: 0.8rem 0 0.3rem 0;
        overflow: hidden;
    }
    .progress-fill {
        height: 100%;
        border-radius: 10px;
        background: linear-gradient(90deg, #f43f5e, #db2777, #ff9a9e);
        background-size: 200% 100%;
        animation: gradientMove 3s ease infinite;
        transition: width 0.5s ease;
    }
    @keyframes gradientMove {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    .progress-text {
        color: #be185d;
        font-size: 0.82rem;
        font-weight: 600;
    }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255,255,255,0.6);
        border-radius: 12px;
        padding: 6px;
        border: 1px solid rgba(255,182,193,0.4);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #4b5563;
        font-weight: 600;
        padding: 0.6rem 1.2rem;
        transition: all 0.2s ease;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #f43f5e, #db2777) !important;
        color: white !important;
        font-weight: 700;
    }
    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #f43f5e 0%, #db2777 100%);
        color: white !important;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.8rem;
        font-weight: 600;
        font-size: 0.95rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(219,39,119,0.3);
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(219,39,119,0.4);
    }
    .stButton > button:active {
        transform: translateY(0);
    }
    .stButton > button p {
        color: white !important;
    }

    /* ── Inputs ── */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: rgba(255,255,255,0.9) !important;
        border: 1px solid rgba(219,39,119,0.2) !important;
        border-radius: 10px !important;
        color: #1f2937 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.3s ease !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #db2777 !important;
        box-shadow: 0 0 0 3px rgba(219,39,119,0.2) !important;
    }

    /* ── Slider ── */
    .stSlider [data-baseweb="slider"] [role="slider"] {
        background: linear-gradient(135deg, #f43f5e, #db2777);
    }

    /* ── Expander ── */
    .streamlit-expanderHeader {
        background: rgba(255,255,255,0.8) !important;
        border-radius: 10px !important;
        border: 1px solid rgba(255,182,193,0.5) !important;
        color: #db2777 !important;
        font-weight: 600 !important;
    }

    /* ── Chat Answer Box ── */
    .ai-answer {
        background: linear-gradient(135deg, rgba(254,204,210,0.4), rgba(255,228,225,0.6));
        border-left: 4px solid #db2777;
        border-radius: 0 12px 12px 0;
        padding: 1.2rem 1.5rem;
        margin-top: 1rem;
        color: #1f2937;
        line-height: 1.7;
    }
    .ai-answer strong {
        color: #9d174d;
    }

    /* ── Warning / Success ── */
    .stAlert {
        border-radius: 12px !important;
    }

    /* ── Divider ── */
    .custom-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(219,39,119,0.2), transparent);
        margin: 1.5rem 0;
        border: none;
    }

    /* ── Sidebar Logo ── */
    .sidebar-logo {
        text-align: center;
        padding: 1.5rem 0 1rem 0;
    }
    .sidebar-logo .logo-icon {
        font-size: 3rem;
        display: block;
        margin-bottom: 0.3rem;
    }
    .sidebar-logo .logo-text {
        font-size: 1.3rem;
        font-weight: 800;
        background: linear-gradient(135deg, #db2777, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .sidebar-logo .logo-sub {
        color: #6b7280;
        font-size: 0.78rem;
        font-weight: 500;
        margin-top: 0.2rem;
    }

    /* ── Delete button ── */
    .delete-btn button {
        background: rgba(239,68,68,0.1) !important;
        color: #ef4444 !important;
        border: 1px solid rgba(239,68,68,0.2) !important;
        font-size: 0.8rem !important;
        padding: 0.3rem 0.8rem !important;
        box-shadow: none !important;
    }
    .delete-btn button:hover {
        background: rgba(239,68,68,0.2) !important;
        box-shadow: 0 4px 12px rgba(239,68,68,0.15) !important;
    }
    .delete-btn button p {
        color: #ef4444 !important;
    }

    /* Checkbox text */
    .stCheckbox span {
        color: #1f2937 !important;
    }

    /* ── Hide default Streamlit elements ── */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background: transparent;
    }
</style>
""", unsafe_allow_html=True)


if "progress" not in st.session_state:
    st.session_state.progress = load_progress()


with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <span class="logo-icon">🌸</span>
        <div class="logo-text">Study Assistant</div>
        <div class="logo-sub">Trợ lý học tập AI cá nhân</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)


    if client is None:
        st.error("⚠️ Chưa cấu hình OPENAI_API_KEY")
    else:
        st.success("✅ API đã kết nối")

    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

    st.markdown("### 🎯 Tạo kế hoạch mới")
    
    create_mode = st.radio("Phương thức tạo", ["Nhập thủ công", "Tải lên Syllabus (PDF)"])
    
    if create_mode == "Nhập thủ công":
        goal = st.text_input("Mục tiêu học tập", placeholder="VD: Python, TOEIC, Machine Learning...")
        num_days = st.slider("📅 Số ngày học", min_value=3, max_value=30, value=7)
    
        create_btn = st.button("🚀 Tạo kế hoạch", use_container_width=True)
    
        if create_btn and goal:
            with st.spinner("🤖 Đang tạo kế hoạch..."):
                plan = generate_plan(goal, num_days)
            today = datetime.today().strftime("%Y-%m-%d")
            st.session_state.progress[goal] = {
                "start_date": today,
                "plan": plan,
                "completed": []
            }
            save_progress(st.session_state.progress)
            st.success("✅ Đã tạo kế hoạch!")
            st.rerun()
            
    else:
        uploaded_file = st.file_uploader("📂 Chọn file Syllabus (PDF)", type=["pdf"])
        create_btn = st.button("🚀 Phân tích & Tạo kế hoạch", use_container_width=True)
        
        if create_btn and uploaded_file is not None:
            if not API_KEY:
                st.error("⚠️ Vui lòng cấu hình OPENAI_API_KEY trước khi dùng tính năng này.")
            else:
                with st.spinner("🤖 Đang đọc PDF và bóc tách dữ liệu (có thể mất vài giây)..."):
                    try:
                        pdf_bytes = uploaded_file.getvalue()
                        pdf_text = extract_text_from_pdf(pdf_bytes)
                        syllabus_data = crack_syllabus(pdf_text, API_KEY)
                        
                        goal = syllabus_data.get("subject_name", "Môn học từ PDF")
                        roadmap = syllabus_data.get("roadmap", [])
                        plan = [f"{step.get('week', '')}: {step.get('topic', '')} - {step.get('learning_objective', '')}" for step in roadmap]
                        
                        if not plan:
                            plan = ["Không tìm thấy lộ trình cụ thể trong PDF."]
                            
                        today = datetime.today().strftime("%Y-%m-%d")
                        st.session_state.progress[goal] = {
                            "start_date": today,
                            "plan": plan,
                            "completed": []
                        }
                        save_progress(st.session_state.progress)
                        st.success(f"✅ Đã tạo kế hoạch cho môn: {goal}!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Lỗi: {str(e)}")
    st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)
    st.markdown("### 📊 Tổng quan")
    total_goals = len(st.session_state.progress)
    total_steps = sum(len(info["plan"]) for info in st.session_state.progress.values())
    total_done = sum(len(info["completed"]) for info in st.session_state.progress.values())
    completion_pct = int((total_done / total_steps * 100)) if total_steps > 0 else 0

    st.metric("Mục tiêu", total_goals)
    st.metric("Hoàn thành", f"{total_done}/{total_steps}")
    st.metric("Tiến độ", f"{completion_pct}%")


st.markdown("""
<div class="hero-header">
    <h1>🌸 AI Trợ lý học tập cá nhân</h1>
    <p>Lên kế hoạch thông minh • Theo dõi tiến độ • Hỏi đáp kiến thức với AI</p>
</div>
""", unsafe_allow_html=True)

# Calculate global metrics
total_goals = len(st.session_state.progress)
total_steps = sum(len(info["plan"]) for info in st.session_state.progress.values())
total_done = sum(len(info["completed"]) for info in st.session_state.progress.values())
completion_pct = int((total_done / total_steps * 100)) if total_steps > 0 else 0

# ─── Metric Cards ────────────────────────────────────────
st.markdown(f"""
<div class="metric-row">
    <div class="metric-card">
        <div class="metric-icon">🎯</div>
        <div class="metric-value">{total_goals}</div>
        <div class="metric-label">Mục tiêu</div>
    </div>
    <div class="metric-card">
        <div class="metric-icon">📝</div>
        <div class="metric-value">{total_steps}</div>
        <div class="metric-label">Tổng bước</div>
    </div>
    <div class="metric-card">
        <div class="metric-icon">✅</div>
        <div class="metric-value">{total_done}</div>
        <div class="metric-label">Đã hoàn thành</div>
    </div>
    <div class="metric-card">
        <div class="metric-icon">📈</div>
        <div class="metric-value">{completion_pct}%</div>
        <div class="metric-label">Tiến độ</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── Tabs ────────────────────────────────────────────────
tab_plan, tab_qa, tab_stats = st.tabs(["📆 Kế hoạch học", "💬 Hỏi đáp AI", "📊 Thống kê"])

# ── Tab 1: Kế hoạch học ──────────────────────────────────
with tab_plan:
    if not st.session_state.progress:
        st.markdown("""
        <div class="glass-card" style="text-align:center; padding:3rem;">
            <h3 style="font-size:1.5rem;">🌟 Chào mừng bạn!</h3>
            <p style="color:#6b7280; font-size:1rem;">Hãy tạo kế hoạch học tập đầu tiên ở thanh bên trái để bắt đầu.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        for goal_name, info in st.session_state.progress.items():
            plan_steps = info["plan"]
            completed = info["completed"]
            done_count = len(completed)
            total_count = len(plan_steps)
            pct = int(done_count / total_count * 100) if total_count > 0 else 0

            # Progress header
            st.markdown(f"""
            <div class="glass-card">
                <h3>🎯 {goal_name}</h3>
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <span class="progress-text">📅 Bắt đầu: {info['start_date']}</span>
                    <span class="progress-text">{done_count}/{total_count} bước ({pct}%)</span>
                </div>
                <div class="progress-container">
                    <div class="progress-fill" style="width:{pct}%;"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"📋 Xem chi tiết {total_count} bước – {goal_name}", expanded=False):
                # We need to trigger a full rerun when a checkbox state changes to update the metrics at the top
                changed = False
                for i, step in enumerate(plan_steps):
                    step_key = f"{goal_name}_{i}"
                    done = step in completed
                    
                    # Store current state
                    is_checked = st.checkbox(step, value=done, key=step_key)
                    
                    if is_checked and not done:
                        completed.append(step)
                        changed = True
                    elif not is_checked and done:
                        completed.remove(step)
                        changed = True

                if changed:
                    save_progress(st.session_state.progress)
                    st.rerun()

                # Delete goal button
                col_spacer, col_del = st.columns([4, 1])
                with col_del:
                    st.markdown('<div class="delete-btn">', unsafe_allow_html=True)
                    if st.button("🗑️ Xóa", key=f"del_{goal_name}"):
                        del st.session_state.progress[goal_name]
                        save_progress(st.session_state.progress)
                        st.rerun()
                    st.markdown('</div>', unsafe_allow_html=True)

# ── Tab 2: Hỏi đáp AI ───────────────────────────────────
with tab_qa:
    st.markdown("""
    <div class="glass-card">
        <h3>💬 Hỏi kiến thức với AI</h3>
        <p style="color:#6b7280; margin-bottom: 0;">Đặt câu hỏi bất kỳ về kiến thức bạn đang học. AI sẽ giải thích rõ ràng và dễ hiểu.</p>
    </div>
    """, unsafe_allow_html=True)

    question = st.text_area(
        "❓ Câu hỏi của bạn:",
        placeholder="VD: Giải thích list comprehension trong Python...",
        height=120
    )

    col1, col2, col3 = st.columns([1, 1, 3])
    with col1:
        send_btn = st.button("🚀 Gửi câu hỏi", use_container_width=True)

    if send_btn and question:
        with st.spinner("🤖 Đang suy nghĩ..."):
            answer = ask_knowledge(question)

        st.markdown(f"""
        <div class="ai-answer">
            <strong>📌 Trợ lý AI trả lời:</strong><br><br>
            {answer}
        </div>
        """, unsafe_allow_html=True)
    elif send_btn and not question:
        st.warning("⚠️ Vui lòng nhập câu hỏi trước khi gửi.")

# ── Tab 3: Thống kê ──────────────────────────────────────
with tab_stats:
    if not st.session_state.progress:
        st.markdown("""
        <div class="glass-card" style="text-align:center; padding:3rem;">
            <h3>📊 Chưa có dữ liệu</h3>
            <p style="color:#6b7280;">Hãy tạo kế hoạch học tập để xem thống kê tại đây.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="glass-card">
            <h3>📊 Thống kê tiến độ học tập</h3>
        </div>
        """, unsafe_allow_html=True)

        for goal_name, info in st.session_state.progress.items():
            plan_steps = info["plan"]
            completed = info["completed"]
            done_count = len(completed)
            total_count = len(plan_steps)
            pct = int(done_count / total_count * 100) if total_count > 0 else 0

            col_name, col_bar, col_pct = st.columns([2, 5, 1])
            with col_name:
                st.markdown(f"**🎯 {goal_name}**")
            with col_bar:
                st.progress(pct / 100)
            with col_pct:
                st.markdown(f"**{pct}%**")

        st.markdown('<div class="custom-divider"></div>', unsafe_allow_html=True)

        # Summary table
        st.markdown("""
        <div class="glass-card">
            <h3>📋 Bảng tổng hợp</h3>
        </div>
        """, unsafe_allow_html=True)

        data = []
        for goal_name, info in st.session_state.progress.items():
            total_count = len(info["plan"])
            done_count = len(info["completed"])
            pct = int(done_count / total_count * 100) if total_count > 0 else 0
            data.append({
                "Mục tiêu": goal_name,
                "Ngày bắt đầu": info["start_date"],
                "Tổng bước": total_count,
                "Đã xong": done_count,
                "Còn lại": total_count - done_count,
                "Tiến độ (%)": pct
            })

        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True, hide_index=True)

