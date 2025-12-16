import streamlit as st
from supabase import create_client, Client
from datetime import datetime

# ============================================
# 頁面設定
# ============================================
st.set_page_config(
    page_title="作業繳交系統",
    page_icon="📚",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# ============================================
# 自訂 CSS 樣式
# ============================================
st.markdown("""
<style>
    /* 主題色彩 */
    :root {
        --primary: #6366f1;
        --primary-dark: #4f46e5;
        --success: #10b981;
        --background: #0f172a;
        --surface: #1e293b;
        --text: #f1f5f9;
        --text-muted: #94a3b8;
    }
    
    /* 隱藏 Streamlit 預設元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* 主容器樣式 */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
    }
    
    /* 標題樣式 */
    .main-title {
        text-align: center;
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #a78bfa 0%, #6366f1 50%, #818cf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 0.5rem;
    }
    
    .subtitle {
        text-align: center;
        color: #94a3b8;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    
    /* 卡片樣式 */
    .card {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 16px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
        box-shadow: 0 4px 24px rgba(0, 0, 0, 0.3);
    }
    
    .card-title {
        color: #e2e8f0;
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* 表格樣式 */
    .record-row {
        background: rgba(15, 23, 42, 0.6);
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
        border-left: 3px solid #6366f1;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    
    .record-row:hover {
        transform: translateX(4px);
        box-shadow: 0 2px 12px rgba(99, 102, 241, 0.2);
    }
    
    .record-name {
        color: #f1f5f9;
        font-weight: 600;
        font-size: 1rem;
    }
    
    .record-info {
        color: #94a3b8;
        font-size: 0.875rem;
    }
    
    .record-time {
        color: #6366f1;
        font-size: 0.75rem;
        font-family: monospace;
    }
    
    /* 輸入框樣式 */
    .stTextInput > div > div > input {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        border-radius: 8px !important;
        color: #f1f5f9 !important;
        padding: 0.75rem 1rem !important;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
    }
    
    /* 按鈕樣式 */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        transition: transform 0.2s, box-shadow 0.2s !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 16px rgba(99, 102, 241, 0.4) !important;
    }
    
    /* 選擇框樣式 */
    .stSelectbox > div > div {
        background: rgba(15, 23, 42, 0.8) !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        border-radius: 8px !important;
    }
    
    /* 成功訊息 */
    .success-message {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.2) 0%, rgba(16, 185, 129, 0.1) 100%);
        border: 1px solid rgba(16, 185, 129, 0.4);
        border-radius: 8px;
        padding: 1rem;
        color: #10b981;
        text-align: center;
    }
    
    /* 統計卡片 */
    .stat-card {
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
    }
    
    .stat-number {
        font-size: 2rem;
        font-weight: 700;
        color: #6366f1;
    }
    
    .stat-label {
        color: #94a3b8;
        font-size: 0.875rem;
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# Supabase 連線（使用 st.secrets）
# ============================================
@st.cache_resource
def init_supabase() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_ANON_KEY"]
    return create_client(url, key)

supabase = init_supabase()
TABLE = "submissions"

# ============================================
# 資料庫操作函數
# ============================================
def submit_homework(student_name: str, class_name: str, assignment: str) -> dict:
    """繳交作業"""
    payload = {
        "student_name": student_name,
        "class": class_name,
        "assignment": assignment
    }
    res = supabase.table(TABLE).insert(payload).execute()
    return res.data

def list_submissions(assignment: str | None = None) -> list:
    """查詢繳交紀錄"""
    q = supabase.table(TABLE).select("id,student_name,class,assignment,submitted_at").order("submitted_at", desc=True)
    if assignment:
        q = q.eq("assignment", assignment)
    res = q.execute()
    return res.data

def get_assignments() -> list:
    """取得所有作業代號"""
    res = supabase.table(TABLE).select("assignment").execute()
    assignments = list(set(r["assignment"] for r in res.data))
    return sorted(assignments)

# ============================================
# 主介面
# ============================================
st.markdown('<h1 class="main-title">📚 作業繳交系統</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">簡單、快速、可靠的作業繳交管理</p>', unsafe_allow_html=True)

# 分頁
tab1, tab2 = st.tabs(["📝 繳交作業", "📋 繳交紀錄"])

# ============================================
# 繳交作業分頁
# ============================================
with tab1:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">✏️ 填寫繳交資訊</div>', unsafe_allow_html=True)
    
    with st.form("submit_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            student_name = st.text_input("👤 姓名", placeholder="請輸入您的姓名")
        
        with col2:
            class_name = st.text_input("🏫 班級", placeholder="例如：資工一A")
        
        assignment = st.text_input("📄 作業代號", placeholder="例如：HW1、期中報告")
        
        submitted = st.form_submit_button("🚀 提交作業", use_container_width=True)
        
        if submitted:
            if student_name and class_name and assignment:
                try:
                    result = submit_homework(student_name.strip(), class_name.strip(), assignment.strip())
                    st.markdown('<div class="success-message">✅ 繳交成功！系統已自動記錄時間。</div>', unsafe_allow_html=True)
                    st.balloons()
                except Exception as e:
                    st.error(f"❌ 繳交失敗：{str(e)}")
            else:
                st.warning("⚠️ 請填寫所有欄位")
    
    st.markdown('</div>', unsafe_allow_html=True)

# ============================================
# 繳交紀錄分頁
# ============================================
with tab2:
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📊 繳交統計</div>', unsafe_allow_html=True)
    
    # 篩選選項
    assignments = get_assignments()
    filter_options = ["全部"] + assignments
    selected = st.selectbox("🔍 篩選作業", filter_options)
    
    # 查詢資料
    filter_value = None if selected == "全部" else selected
    records = list_submissions(filter_value)
    
    # 統計數據
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f'''
        <div class="stat-card">
            <div class="stat-number">{len(records)}</div>
            <div class="stat-label">繳交總數</div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col2:
        unique_students = len(set(r["student_name"] for r in records)) if records else 0
        st.markdown(f'''
        <div class="stat-card">
            <div class="stat-number">{unique_students}</div>
            <div class="stat-label">學生人數</div>
        </div>
        ''', unsafe_allow_html=True)
    
    with col3:
        unique_classes = len(set(r["class"] for r in records)) if records else 0
        st.markdown(f'''
        <div class="stat-card">
            <div class="stat-number">{unique_classes}</div>
            <div class="stat-label">班級數</div>
        </div>
        ''', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 紀錄列表
    st.markdown('<div class="card">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📜 繳交明細</div>', unsafe_allow_html=True)
    
    if records:
        for r in records:
            # 格式化時間
            time_str = r["submitted_at"]
            if time_str:
                try:
                    dt = datetime.fromisoformat(time_str.replace("Z", "+00:00"))
                    time_display = dt.strftime("%Y-%m-%d %H:%M:%S")
                except:
                    time_display = time_str
            else:
                time_display = "N/A"
            
            st.markdown(f'''
            <div class="record-row">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span class="record-name">{r["student_name"]}</span>
                        <span class="record-info"> • {r["class"]} • {r["assignment"]}</span>
                    </div>
                    <span class="record-time">🕐 {time_display}</span>
                </div>
            </div>
            ''', unsafe_allow_html=True)
    else:
        st.info("📭 尚無繳交紀錄")
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # 重新整理按鈕
    if st.button("🔄 重新整理", use_container_width=True):
        st.rerun()
