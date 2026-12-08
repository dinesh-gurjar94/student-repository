import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
import database as db

st.set_page_config(
    page_title="Smart Campus | Attendance & Notices",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

db.init_db()

# -------------------- PREMIUM UI THEME --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(135deg,#F7F8FF 0%,#EEF2FF 100%); }
.block-container { max-width: 1500px; padding-top: 1.7rem; padding-bottom: 2.5rem; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#111827 0%,#24205C 55%,#4338CA 100%);
    border-right: 1px solid rgba(255,255,255,.12);
}
[data-testid="stSidebar"] * { color: #F8FAFC !important; }
[data-testid="stSidebar"] .stRadio label { padding: 7px 4px; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#CBD5E1; }
h1 { color:#172554; font-weight:800; letter-spacing:-1.1px; }
h2,h3 { color:#243B70; font-weight:750; }
[data-testid="stMetric"] {
    background:#FFFFFF; padding:20px 22px; border-radius:18px;
    border:1px solid #E5EAF5; box-shadow:0 8px 24px rgba(30,41,90,.07);
}
[data-testid="stMetricLabel"] { color:#64748B; font-weight:600; }
[data-testid="stMetricValue"] { color:#312E81; font-weight:800; }
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
    background:linear-gradient(100deg,#4F46E5,#7C3AED); color:white;
    border:0; border-radius:11px; font-weight:700; min-height:42px;
    transition:all .2s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover,
.stDownloadButton > button:hover {
    color:white; border:0; transform:translateY(-2px);
    box-shadow:0 7px 18px rgba(79,70,229,.22);
}
.stTextInput input, .stTextArea textarea, .stDateInput input {
    border-radius:10px; background:#fff;
}
[data-testid="stVerticalBlockBorderWrapper"] {
    background:#fff; border:1px solid #E5EAF5; border-radius:16px;
    box-shadow:0 5px 18px rgba(30,41,90,.045);
}
.stTabs [data-baseweb="tab"] { font-weight:700; }
.stTabs [aria-selected="true"] { color:#4F46E5 !important; }
.notice-card {
    background:#fff; padding:18px 20px; border-radius:15px;
    border:1px solid #E5EAF5; border-left:5px solid #6366F1;
    box-shadow:0 5px 18px rgba(30,41,90,.06); margin:10px 0;
}
.hero {
    background:linear-gradient(115deg,#1E1B4B 0%,#4338CA 55%,#7C3AED 100%);
    border-radius:22px; padding:28px 32px; color:white;
    box-shadow:0 12px 30px rgba(67,56,202,.20); margin-bottom:20px;
}
.hero h1 { color:white !important; margin:0; font-size:30px; }
.hero p { color:#E0E7FF; margin:8px 0 0 0; }
.login-wrap {
    background:white; padding:26px; border:1px solid #E5EAF5;
    border-radius:20px; box-shadow:0 15px 40px rgba(30,41,90,.09);
}
div[data-testid="stDataFrame"] { border:1px solid #E5EAF5; border-radius:12px; }
</style>
""", unsafe_allow_html=True)

# -------------------- SESSION / HELPERS --------------------
if "user" not in st.session_state:
    st.session_state.user = None

def logout():
    st.session_state.user = None
    st.rerun()

def hero(title, subtitle):
    st.markdown(
        f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True
    )

def login_screen():
    st.markdown("<br>", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.15, 1])
    with center:
        st.markdown("""
        <div class="login-wrap">
          <div style="font-size:42px;text-align:center">🎓</div>
          <h1 style="text-align:center;margin:0">Smart Campus</h1>
          <p style="text-align:center;color:#64748B">
            Online Notice Board & Attendance Management
          </p>
        </div>
        """, unsafe_allow_html=True)
        with st.form("login_form"):
            st.subheader("Welcome back")
            username = st.text_input("Username / Student ID", placeholder="Enter username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            submitted = st.form_submit_button("Sign in", use_container_width=True)
        if submitted:
            user = db.authenticate(username, password)
            if user:
                st.session_state.user = user
                st.rerun()
            else:
                st.error("Incorrect username or password.")
        st.caption("Demo administrator: username `admin` · password `admin123`")

def admin_dashboard():
    students = db.get_students()
    today_rows = db.get_attendance(date.today(), date.today())
    present = sum(1 for r in today_rows if r["status"] in ("Present", "Late"))
    absent = sum(1 for r in today_rows if r["status"] == "Absent")
    total = len(students)
    rate = (present / len(today_rows) * 100) if today_rows else 0

    hero("🎓 Smart Campus Dashboard", "Your institution at a glance — students, attendance and announcements.")
    st.caption(f"Administrator: {st.session_state.user['username']}  ·  {date.today().strftime('%A, %d %B %Y')}")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("👥 Total Students", total)
    c2.metric("✅ Present / Late", present)
    c3.metric("❌ Absent Today", absent)
    c4.metric("📈 Attendance Rate", f"{rate:.1f}%")

    left, right = st.columns([1.55, 1])
    with left:
        st.subheader("📊 Attendance — Last 7 Days")
        records = db.get_attendance(date.today() - timedelta(days=6), date.today())
        if records:
            df = pd.DataFrame([dict(r) for r in records])
            summary = df.groupby(["attendance_date", "status"]).size().reset_index(name="Students")
            fig = px.bar(
                summary, x="attendance_date", y="Students", color="status",
                barmode="group", color_discrete_map={
                    "Present": "#4F46E5", "Absent": "#F43F5E", "Late": "#F59E0B"
                }
            )
            fig.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=10,r=10,t=20,b=10), legend_title_text="Status",
                xaxis_title="", yaxis_title="Students"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No attendance data yet. Mark attendance to see analytics.")

    with right:
        st.subheader("📢 Latest Notices")
        notices = db.get_notices()[:4]
        if notices:
            for n in notices:
                st.markdown(
                    f"""<div class="notice-card"><b>{n['title']}</b>
                    <div style="font-size:12px;color:#64748B;margin:5px 0">
                    {n['category']} · {n['created_at']}</div>
                    <div style="color:#334155">{n['message']}</div></div>""",
                    unsafe_allow_html=True
                )
        else:
            st.info("No notices published yet.")

def students_page():
    hero("👨‍🎓 Student Management", "Register, view and manage student accounts.")
    with st.expander("＋ Register a New Student", expanded=True):
        with st.form("add_student", clear_on_submit=True):
            a, b = st.columns(2)
            code = a.text_input("Student ID *", placeholder="DTP001")
            name = b.text_input("Full Name *", placeholder="Student full name")
            email = a.text_input("Email Address")
            phone = b.text_input("Phone Number")
            course = a.text_input("Course / Batch", placeholder="Data Analytics")
            password = b.text_input("Initial Password *", type="password")
            ok = st.form_submit_button("＋ Register Student", use_container_width=True)
            if ok:
                if not code.strip() or not name.strip() or not password:
                    st.error("Student ID, name and password are required.")
                elif len(password) < 6:
                    st.error("Use a password with at least 6 characters.")
                else:
                    try:
                        db.add_student(code, name, email, phone, course, password)
                        st.success(f"{name} registered successfully. Login ID: {code}")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Could not register student. Student ID may already exist. Details: {exc}")

    st.subheader("📋 Registered Students")
    rows = db.get_students()
    if rows:
        df = pd.DataFrame([dict(r) for r in rows])
        st.dataframe(
            df[["student_code", "name", "email", "phone", "course"]],
            use_container_width=True, hide_index=True
        )
        options = {f"{r['student_code']} — {r['name']}": r["id"] for r in rows}
        selected = st.selectbox("Select a student to delete", [""] + list(options))
        if selected and st.button("🗑️ Delete Selected Student"):
            db.delete_student(options[selected])
            st.success("Student deleted.")
            st.rerun()
    else:
        st.info("No students registered. Add your first student above.")

def attendance_page():
    hero("📝 Attendance Management", "Record daily attendance and update existing entries.")
    students = db.get_students()
    if not students:
        st.warning("Please register students before marking attendance.")
        return
    selected_date = st.date_input("Select Attendance Date", value=date.today())
    existing = {
        r["student_id"]: r["status"]
        for r in db.get_attendance(selected_date, selected_date)
    }
    st.caption("Choose Present, Absent or Late for each student.")
    with st.form("attendance_form"):
        choices = {}
        for s in students:
            c1, c2, c3 = st.columns([2.1, 1.4, 1])
            c1.markdown(f"**{s['student_code']} — {s['name']}**")
            c2.caption(s["course"] or "Course not assigned")
            current = existing.get(s["id"], "Present")
            choices[s["id"]] = c3.selectbox(
                "Status", ["Present", "Absent", "Late"],
                index=["Present", "Absent", "Late"].index(current),
                key=f"att_{s['id']}", label_visibility="collapsed"
            )
        save = st.form_submit_button("💾 Save Attendance", use_container_width=True)
    if save:
        for student_id, status in choices.items():
            db.save_attendance(
                student_id, selected_date, status,
                st.session_state.user["username"]
            )
        st.success(f"Attendance saved for {len(choices)} students on {selected_date}.")
        st.rerun()

def notices_page():
    hero("📢 Online Notice Board", "Publish important updates, holidays, events and exam announcements.")
    with st.expander("＋ Create New Notice", expanded=True):
        with st.form("notice_form", clear_on_submit=True):
            title = st.text_input("Notice Title *", placeholder="e.g. Holiday Announcement")
            category = st.selectbox("Notice Category", ["General", "Important", "Holiday", "Exam", "Event"])
            message = st.text_area("Notice Message *", height=120, placeholder="Write your announcement...")
            publish = st.form_submit_button("📣 Publish Notice", use_container_width=True)
            if publish:
                if title.strip() and message.strip():
                    db.add_notice(title, message, category, st.session_state.user["username"])
                    st.success("Notice published successfully.")
                    st.rerun()
                else:
                    st.error("Please enter both notice title and message.")
    st.subheader("📌 Published Notices")
    notices = db.get_notices()
    if notices:
        for n in notices:
            with st.container(border=True):
                col1, col2 = st.columns([5, 1])
                col1.markdown(f"### {n['title']}")
                col1.caption(f"{n['category']} · Posted by {n['posted_by']} · {n['created_at']}")
                st.write(n["message"])
                if col2.button("Delete", key=f"delete_notice_{n['id']}"):
                    db.delete_notice(n["id"])
                    st.rerun()
    else:
        st.info("No notices published yet.")

def reports_page(student_id=None):
    hero("📈 Attendance Reports", "Review attendance records, calculate attendance rates and export CSV reports.")
    a, b = st.columns(2)
    start = a.date_input("From Date", value=date.today() - timedelta(days=30), key=f"from_{student_id}")
    end = b.date_input("To Date", value=date.today(), key=f"to_{student_id}")
    if start > end:
        st.error("From Date cannot be later than To Date.")
        return
    rows = db.get_attendance(start, end, student_id)
    if rows:
        df = pd.DataFrame([dict(r) for r in rows])
        counted_present = int(df["status"].isin(["Present", "Late"]).sum())
        total_records = len(df)
        rate = counted_present / total_records * 100 if total_records else 0
        m1, m2, m3 = st.columns(3)
        m1.metric("Attendance Rate", f"{rate:.1f}%")
        m2.metric("Present / Late", counted_present)
        m3.metric("Absent", int((df["status"] == "Absent").sum()))
        st.dataframe(
            df[["student_code", "name", "course", "attendance_date", "status"]],
            use_container_width=True, hide_index=True
        )
        chart_data = df.groupby("status").size().reset_index(name="Count")
        fig = px.pie(chart_data, names="status", values="Count", hole=.55,
                     color="status", color_discrete_map={
                         "Present":"#4F46E5","Absent":"#F43F5E","Late":"#F59E0B"
                     })
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", margin=dict(t=20,b=10))
        st.plotly_chart(fig, use_container_width=True)
        st.download_button(
            "⬇️ Download Attendance CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name="attendance_report.csv",
            mime="text/csv",
            use_container_width=True
        )
    else:
        st.info("No attendance records found for this date range.")

def student_portal():
    student = db.get_student_by_user(st.session_state.user["student_id"])
    if not student:
        st.error("Student profile not found. Please contact the administrator.")
        return
    hero(f"👋 Welcome, {student['name']}", f"Student ID: {student['student_code']} · Course: {student['course'] or 'Not assigned'}")
    tab1, tab2 = st.tabs(["📢 Notice Board", "📋 My Attendance"])
    with tab1:
        notices = db.get_notices()
        if notices:
            for n in notices:
                with st.container(border=True):
                    st.markdown(f"### {n['title']}")
                    st.caption(f"{n['category']} · {n['created_at']}")
                    st.write(n["message"])
        else:
            st.info("No notices available.")
    with tab2:
        reports_page(student["id"])

# -------------------- APP ROUTING --------------------
if st.session_state.user is None:
    login_screen()
else:
    user = st.session_state.user
    with st.sidebar:
        st.markdown("# 🎓 Smart Campus")
        st.caption("NOTICE BOARD & ATTENDANCE")
        st.divider()
        st.markdown(f"**Signed in:** {user['username']}")
        if user["role"] == "admin":
            page = st.radio(
                "MAIN MENU",
                ["Dashboard", "Students", "Attendance", "Notice Board", "Reports"],
                label_visibility="visible"
            )
        else:
            page = "Student Portal"
        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            logout()

    if user["role"] == "admin":
        if page == "Dashboard":
            admin_dashboard()
        elif page == "Students":
            students_page()
        elif page == "Attendance":
            attendance_page()
        elif page == "Notice Board":
            notices_page()
        elif page == "Reports":
            reports_page()
    else:
        student_portal()
