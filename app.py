import streamlit as st
import mysql.connector
from mysql.connector import Error
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import date, datetime
import re
 
# ─── Page Config ────────────────────────────────────────────────────────────
 
st.set_page_config(
    page_title="PatentOS — Lifecycle Management",
    page_icon="🏛",
    layout="wide",
    initial_sidebar_state="expanded",
)
 
# ─── Custom CSS ─────────────────────────────────────────────────────────────
 
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=DM+Sans:wght@300;400;500;600&display=swap');
 
:root {
    --navy: #0d1b2a;
    --navy-mid: #1b2d40;
    --accent: #c8a96e;
    --accent-light: #e8cfa0;
    --surface: #162230;
    --surface-raised: #1e2f42;
    --text-primary: #e8e4dc;
    --text-muted: #8899aa;
    --border: rgba(200,169,110,0.18);
    --success: #4caf7d;
    --danger: #e05c5c;
    --warning: #e8a24a;
    --info: #5ba4cf;
}
 
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}
 
/* Global background */
.stApp {
    background: linear-gradient(160deg, #0a1520 0%, #0d1b2a 50%, #0a1118 100%);
}
 
/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1b2a 0%, #0a1520 100%) !important;
    border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] .stRadio label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span {
    color: var(--text-primary) !important;
}
 
/* Headers */
h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: var(--text-primary) !important;
}
h1 { color: var(--accent) !important; letter-spacing: -0.5px; }
 
/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(135deg, var(--surface) 0%, var(--surface-raised) 100%);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1rem 1.25rem !important;
    transition: transform 0.2s, box-shadow 0.2s;
}
[data-testid="stMetric"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(200,169,110,0.12);
}
[data-testid="stMetricLabel"] { color: var(--text-muted) !important; font-size: 0.78rem !important; text-transform: uppercase; letter-spacing: 1px; }
[data-testid="stMetricValue"] { color: var(--accent) !important; font-family: 'Playfair Display', serif !important; font-size: 2rem !important; }
 
/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #c8a96e 0%, #a8893e 100%) !important;
    color: #0d1b2a !important;
    border: none !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-family: 'DM Sans', sans-serif !important;
    letter-spacing: 0.3px !important;
    transition: all 0.2s ease !important;
    padding: 0.5rem 1.25rem !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(200,169,110,0.35) !important;
}
 
/* Danger button override for delete */
.danger-zone .stButton > button {
    background: linear-gradient(135deg, #e05c5c 0%, #b03030 100%) !important;
    color: white !important;
}
 
/* Form inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea,
.stSelectbox > div > div > div {
    background: var(--surface-raised) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px rgba(200,169,110,0.18) !important;
}
 
/* Dataframe */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    overflow: hidden;
}
 
/* Success / error / info / warning */
.stSuccess { background: rgba(76,175,125,0.12) !important; border-left: 3px solid var(--success) !important; border-radius: 8px !important; }
.stError   { background: rgba(224, 92, 92,0.12) !important; border-left: 3px solid var(--danger) !important;  border-radius: 8px !important; }
.stWarning { background: rgba(232,162, 74,0.12) !important; border-left: 3px solid var(--warning) !important; border-radius: 8px !important; }
.stInfo    { background: rgba( 91,164,207,0.10) !important; border-left: 3px solid var(--info) !important;    border-radius: 8px !important; }
 
/* Sidebar buttons */
section[data-testid="stSidebar"] .stButton > button {
    background: transparent !important;
    color: var(--text-primary) !important;
    border: 1px solid var(--border) !important;
    width: 100%;
    text-align: left !important;
    justify-content: flex-start !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: var(--surface-raised) !important;
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    transform: none !important;
    box-shadow: none !important;
}
 
/* Section card helper */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 1.5rem;
    margin-bottom: 1.25rem;
}
 
/* Badge */
.badge {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
.badge-granted  { background: rgba(76,175,125,0.18); color: #4caf7d; border: 1px solid rgba(76,175,125,0.3); }
.badge-pending  { background: rgba(232,162, 74,0.18); color: #e8a24a; border: 1px solid rgba(232,162,74,0.3); }
.badge-expired  { background: rgba(224, 92, 92,0.18); color: #e05c5c; border: 1px solid rgba(224,92,92,0.3); }
.badge-review   { background: rgba( 91,164,207,0.18); color: #5ba4cf; border: 1px solid rgba(91,164,207,0.3); }
 
/* Divider */
.styled-hr { border: none; border-top: 1px solid var(--border); margin: 1.5rem 0; }
 
/* Sidebar brand */
.sidebar-brand {
    font-family: 'Playfair Display', serif;
    font-size: 1.25rem;
    font-weight: 700;
    color: var(--accent);
    letter-spacing: -0.3px;
    margin-bottom: 0.25rem;
}
.sidebar-sub {
    font-size: 0.72rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 1.5px;
}
 
/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surface) !important;
    border-radius: 10px 10px 0 0 !important;
    border-bottom: 1px solid var(--border) !important;
    gap: 0;
}
.stTabs [data-baseweb="tab"] {
    color: var(--text-muted) !important;
    font-weight: 500 !important;
}
.stTabs [aria-selected="true"] {
    color: var(--accent) !important;
    border-bottom: 2px solid var(--accent) !important;
    background: transparent !important;
}
 
/* Expander */
.streamlit-expanderHeader {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
}
</style>
""", unsafe_allow_html=True)
 
 
# ─── Session State Init ──────────────────────────────────────────────────────
 
def init_state():
    ss = st.session_state
    ss.setdefault("logged_in", False)
    ss.setdefault("role", None)
    ss.setdefault("user_id", None)
    ss.setdefault("username", None)
    ss.setdefault("show_login", False)
    ss.setdefault("show_inv_register", False)
    ss.setdefault("show_rev_register", False)
    ss.setdefault("show_opposition", False)
    ss.setdefault("_guest_page", None)
 
init_state()
 
 
# ─── DB Connection ───────────────────────────────────────────────────────────
 
def get_db_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="enter_your_pswd",   # ← update your password here
            database="patent_system",
            autocommit=False,
            connection_timeout=10,
        )
        return conn
    except Error as e:
        st.error(f"⚠️ Database connection failed: {e}")
        return None
 
 
# ─── Query Helpers ───────────────────────────────────────────────────────────
 
def df_from_query(conn, query, params=None, columns=None):
    try:
        cur = conn.cursor()
        cur.execute(query, params or ())
        rows = cur.fetchall()
        if not rows:
            return pd.DataFrame(columns=columns) if columns else pd.DataFrame()
        if columns:
            return pd.DataFrame(rows, columns=columns)
        cols = [c[0] for c in cur.description] if cur.description else None
        return pd.DataFrame(rows, columns=cols) if cols else pd.DataFrame(rows)
    except Exception as e:
        st.error(f"Query error: {e}")
        return pd.DataFrame()
 
def get_total_patents(conn):
    cur = conn.cursor(); cur.execute("SELECT COUNT(*) FROM Patents"); return cur.fetchone()[0]
 
def get_active_patents(conn):
    cur = conn.cursor(); cur.execute("SELECT COUNT(*) FROM Patents WHERE Status='Granted'"); return cur.fetchone()[0]
 
def get_expired_patents(conn):
    cur = conn.cursor(); cur.execute("SELECT COUNT(*) FROM Patents WHERE Status='Expired'"); return cur.fetchone()[0]
 
def get_upcoming_renewals(conn):
    cur = conn.cursor()
    cur.execute("""SELECT COUNT(*) FROM Renewals
        WHERE Expiry_Date > CURDATE() AND Expiry_Date <= DATE_ADD(CURDATE(), INTERVAL 30 DAY)""")
    return cur.fetchone()[0]
 
def get_pending_count(conn):
    cur = conn.cursor(); cur.execute("SELECT COUNT(*) FROM Patents WHERE Status='Pending'"); return cur.fetchone()[0]
 
def get_domains(conn):
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT Domain FROM Patents WHERE Domain IS NOT NULL AND Domain != '' ORDER BY Domain")
    return [r[0] for r in cur.fetchall()]
 
def get_patent_list(conn):
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT P_ID, Title, Filing_Date, Domain, Status, Patent_Type, Appl_Name FROM Patents ORDER BY Filing_Date DESC")
    return cur.fetchall()
 
def validate_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email.strip()))
 
def validate_phone(phone: str) -> bool:
    return bool(re.match(r"^[\d\s\-\+\(\)]{7,20}$", phone.strip())) if phone.strip() else True
 
 
# ─── Status Badge ────────────────────────────────────────────────────────────
 
def status_badge(status):
    cls_map = {
        "Granted": "badge-granted", "Expired": "badge-expired",
        "Pending": "badge-pending", "Under Review": "badge-review",
        "In Progress": "badge-review", "Rejected": "badge-expired",
        "Approved": "badge-granted", "Withdrawn": "badge-expired",
    }
    cls = cls_map.get(status, "badge-pending")
    return f'<span class="badge {cls}">{status}</span>'
 
 
# ─── Sidebar Helpers ─────────────────────────────────────────────────────────
 
def sidebar_brand(subtitle=""):
    st.sidebar.markdown(f"""
    <div class="sidebar-brand">🏛 PatentOS</div>
    <div class="sidebar-sub">{subtitle or "Patent Lifecycle System"}</div>
    <hr style="border-color: var(--border); margin: 0.75rem 0 1rem;">
    """, unsafe_allow_html=True)
 
 
# ─── GUEST SHELL ─────────────────────────────────────────────────────────────
 
def clear_guest_nav():
    """Reset all guest navigation flags before switching pages.
    Without this, the old flag stays True and the previous page keeps rendering."""
    st.session_state.show_inv_register = False
    st.session_state.show_rev_register = False
    st.session_state.show_opposition   = False
    st.session_state.show_login        = False
    st.session_state._guest_page       = None
 
 
def render_guest_shell(conn):
    sidebar_brand("Public Access")
    with st.sidebar:
        view = st.radio("Navigate", ["🏠 Home", "📊 Public Stats"], label_visibility="collapsed")
        st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
        st.markdown("**Quick Actions**")
        if st.button("👨‍🔬 Register as Inventor"):
            clear_guest_nav(); st.session_state.show_inv_register = True; st.rerun()
        if st.button("⚖️ Register as Reviewer"):
            clear_guest_nav(); st.session_state.show_rev_register = True; st.rerun()
        if st.button("🗣️ File an Opposition"):
            clear_guest_nav(); st.session_state.show_opposition = True; st.rerun()
 
        st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
        st.markdown("**DB Features (Guest)**")
        if st.button("🔢 Patent Age Calculator"):
            clear_guest_nav(); st.session_state._guest_page = "age_calc"; st.rerun()
        if st.button("📂 Patents by Domain (Procedure)"):
            clear_guest_nav(); st.session_state._guest_page = "domain_proc"; st.rerun()
        if st.button("🔗 Join Query Viewer"):
            clear_guest_nav(); st.session_state._guest_page = "join_view"; st.rerun()
        if st.button("🧩 Nested Query Viewer"):
            clear_guest_nav(); st.session_state._guest_page = "nested_view"; st.rerun()
        if st.button("📈 Aggregate Query Viewer"):
            clear_guest_nav(); st.session_state._guest_page = "agg_view"; st.rerun()
 
        st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
        if st.button("🔐 Login"):
            clear_guest_nav(); st.session_state.show_login = True; st.rerun()
 
    # When the user clicks Home or Public Stats while a sub-page is open,
    # clear all flags so the radio always wins.
    any_subpage_active = (
        st.session_state.show_inv_register or st.session_state.show_rev_register
        or st.session_state.show_opposition or st.session_state.show_login
        or st.session_state._guest_page is not None
    )
    prev_view = st.session_state.get("_guest_radio_prev", view)
    if view != prev_view and any_subpage_active:
        st.session_state["_guest_radio_prev"] = view
        clear_guest_nav()
        st.rerun()
    st.session_state["_guest_radio_prev"] = view
 
    # Routing — flags take priority over radio selection
    if st.session_state.show_inv_register:
        render_inventor_register(conn); return
    if st.session_state.show_rev_register:
        render_reviewer_register(conn); return
    if st.session_state.show_opposition:
        render_public_opposition(conn); return
    if st.session_state.show_login:
        render_login(conn); return
 
    gp = st.session_state._guest_page
    if gp == "age_calc":      age_calculator_ui(conn, allow_inventor=False); return
    if gp == "domain_proc":   domain_procedure_ui(conn); return
    if gp == "join_view":     join_query_view(conn); return
    if gp == "nested_view":   nested_query_view(conn); return
    if gp == "agg_view":      aggregate_query_view(conn); return
 
    if "Home" in view:
        render_home_page()
    else:
        render_public_stats(conn)
 
 
# ─── HOME PAGE ───────────────────────────────────────────────────────────────
 
def render_home_page():
    st.markdown("""
    <h1 style="font-size:2.8rem; margin-bottom:0.3rem;">PatentOS</h1>
    <p style="color:#8899aa; font-size:1.05rem; margin-bottom:2rem; font-weight:300; letter-spacing:0.3px;">
        Patent Lifecycle Management System — From filing to grant, renewals and beyond.
    </p>
    """, unsafe_allow_html=True)
 
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""<div class="card">
        <h3 style="color:#c8a96e; font-size:1.1rem;">📝 File Patents</h3>
        <p style="color:#8899aa; font-size:0.88rem; margin:0;">Inventors register and submit patent applications with full metadata and descriptions.</p>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="card">
        <h3 style="color:#c8a96e; font-size:1.1rem;">🔍 Expert Review</h3>
        <p style="color:#8899aa; font-size:0.88rem; margin:0;">Domain experts review, approve or request revisions on assigned patents.</p>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="card">
        <h3 style="color:#c8a96e; font-size:1.1rem;">🏛 Admin Control</h3>
        <p style="color:#8899aa; font-size:0.88rem; margin:0;">Administrators oversee the entire lifecycle, manage renewals, costs, and audit trails.</p>
        </div>""", unsafe_allow_html=True)
 
    st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
    st.markdown("""
    <p style="color:#8899aa; font-size:0.9rem;">
    Use the sidebar to <b style="color:#c8a96e;">register</b> as Inventor/Reviewer,
    <b style="color:#c8a96e;">log in</b> for role-specific dashboards, or explore
    <b style="color:#c8a96e;">public stats & DB features</b> without signing in.
    </p>
    """, unsafe_allow_html=True)
 
 
# ─── PUBLIC STATS ────────────────────────────────────────────────────────────
 
def render_public_stats(conn):
    st.markdown("<h1>Public Patent Statistics</h1>", unsafe_allow_html=True)
 
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Patents",      get_total_patents(conn))
    c2.metric("Granted",            get_active_patents(conn))
    c3.metric("Expired",            get_expired_patents(conn))
    c4.metric("Pending",            get_pending_count(conn))
    c5.metric("Renewals Due (30d)", get_upcoming_renewals(conn))
 
    st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
    df_dom  = df_from_query(conn, "SELECT Domain, COUNT(*) AS Count FROM Patents WHERE Domain IS NOT NULL GROUP BY Domain", columns=["Domain","Count"])
    df_type = df_from_query(conn, "SELECT Patent_Type, COUNT(*) AS Count FROM Patents GROUP BY Patent_Type", columns=["Type","Count"])
    df_stat = df_from_query(conn, "SELECT Status, COUNT(*) AS Count FROM Patents GROUP BY Status", columns=["Status","Count"])
 
    c1, c2 = st.columns(2)
    with c1:
        if not df_dom.empty:
            fig = px.pie(df_dom, names="Domain", values="Count", title="Distribution by Domain",
                         color_discrete_sequence=px.colors.sequential.Oranges_r, hole=0.38)
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="#e8e4dc", title_font_color="#c8a96e")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No domain data available yet.")
    with c2:
        if not df_stat.empty:
            fig2 = px.bar(df_stat, x="Status", y="Count", title="Patent Status Breakdown",
                          color="Count", color_continuous_scale=["#1e2f42","#c8a96e"])
            fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               font_color="#e8e4dc", title_font_color="#c8a96e",
                               xaxis=dict(gridcolor="rgba(200,169,110,0.1)"),
                               yaxis=dict(gridcolor="rgba(200,169,110,0.1)"))
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No status data available yet.")
 
    # Timeline chart — patents filed over time
    df_time = df_from_query(conn, "SELECT DATE_FORMAT(Filing_Date,'%Y-%m') AS Month, COUNT(*) AS Count FROM Patents GROUP BY Month ORDER BY Month")
    if not df_time.empty and len(df_time) > 1:
        fig3 = px.line(df_time, x="Month", y="Count", title="Patents Filed Over Time",
                       markers=True, color_discrete_sequence=["#c8a96e"])
        fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           font_color="#e8e4dc", title_font_color="#c8a96e",
                           xaxis=dict(gridcolor="rgba(200,169,110,0.1)"),
                           yaxis=dict(gridcolor="rgba(200,169,110,0.1)"))
        st.plotly_chart(fig3, use_container_width=True)
 
 
# ─── REGISTER INVENTOR ───────────────────────────────────────────────────────
 
def render_inventor_register(conn):
    st.markdown("<h1>Register as Inventor</h1>", unsafe_allow_html=True)
    with st.form("inv_reg", clear_on_submit=False):
        c1, c2 = st.columns(2)
        name   = c1.text_input("Full Name *")
        org    = c2.text_input("Organization")
        email  = c1.text_input("Email Address *")
        phone  = c2.text_input("Phone Number")
        pw     = c1.text_input("Password *", type="password")
        pw2    = c2.text_input("Confirm Password *", type="password")
        submitted = st.form_submit_button("Create Inventor Account", use_container_width=True)
 
    if not submitted:
        if st.button("← Back", key="inv_back"):
            clear_guest_nav(); st.rerun()
        return
 
    # Validation
    errors = []
    if not name.strip():      errors.append("Full Name is required.")
    if not email.strip():     errors.append("Email is required.")
    elif not validate_email(email): errors.append("Please enter a valid email address.")
    if not pw:                errors.append("Password is required.")
    elif len(pw) < 6:         errors.append("Password must be at least 6 characters.")
    elif pw != pw2:           errors.append("Passwords do not match.")
    if phone and not validate_phone(phone): errors.append("Phone number format is invalid.")
 
    if errors:
        for e in errors: st.error(e)
        return
 
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM Inventors WHERE Email=%s", (email.strip(),))
        if cur.fetchone()[0] > 0:
            st.error("This email is already registered as an inventor.")
            return
        cur.execute(
            "INSERT INTO Inventors (Name, Organization, Email, Phone_No, Password) VALUES (%s,%s,%s,%s,%s)",
            (name.strip(), org.strip(), email.strip(), phone.strip(), pw)
        )
        conn.commit()
        st.success(f"✅ Account created for **{name.strip()}**! You can now log in from the sidebar.")
        clear_guest_nav()
        st.rerun()
    except Exception as e:
        conn.rollback()
        st.error(f"Registration failed: {e}")
 
 
# ─── REGISTER REVIEWER ───────────────────────────────────────────────────────
 
def render_reviewer_register(conn):
    st.markdown("<h1>Register as Reviewer</h1>", unsafe_allow_html=True)
    with st.form("rev_reg", clear_on_submit=False):
        c1, c2 = st.columns(2)
        name        = c1.text_input("Full Name *")
        designation = c2.text_input("Designation *")
        org         = c1.text_input("Organisation")
        email       = c2.text_input("Email Address *")
        pw          = c1.text_input("Password *", type="password")
        pw2         = c2.text_input("Confirm Password *", type="password")
        submitted   = st.form_submit_button("Create Reviewer Account", use_container_width=True)
 
    if not submitted:
        if st.button("← Back", key="rev_back"):
            clear_guest_nav(); st.rerun()
        return
 
    errors = []
    if not name.strip():        errors.append("Full Name is required.")
    if not designation.strip(): errors.append("Designation is required.")
    if not email.strip():       errors.append("Email is required.")
    elif not validate_email(email): errors.append("Please enter a valid email address.")
    if not pw:                  errors.append("Password is required.")
    elif len(pw) < 6:           errors.append("Password must be at least 6 characters.")
    elif pw != pw2:             errors.append("Passwords do not match.")
 
    if errors:
        for e in errors: st.error(e)
        return
 
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM Reviewers WHERE Email=%s", (email.strip(),))
        if cur.fetchone()[0] > 0:
            st.error("This email is already registered as a reviewer.")
            return
        cur.execute(
            "INSERT INTO Reviewers (Email, Name, Designation, Organisation, Comment, Password, Is_Active) VALUES (%s,%s,%s,%s,%s,%s,TRUE)",
            (email.strip(), name.strip(), designation.strip(), org.strip(), "", pw)
        )
        conn.commit()
        st.success(f"✅ Reviewer account created for **{name.strip()}**! You can now log in.")
        clear_guest_nav()
        st.rerun()
    except Exception as e:
        conn.rollback()
        st.error(f"Registration failed: {e}")
 
 
# ─── PUBLIC OPPOSITION ───────────────────────────────────────────────────────
 
def render_public_opposition(conn):
    st.markdown("<h1>File a Patent Opposition</h1>", unsafe_allow_html=True)
    st.info("🔔 Oppositions are publicly recorded and reviewed by administrators.")
 
    # Show existing patents for reference
    with st.expander("📋 Browse granted patents to identify the correct title"):
        df_p = df_from_query(conn, "SELECT P_ID, Title, Domain, Filing_Date FROM Patents WHERE Status='Granted' ORDER BY Title")
        if not df_p.empty:
            st.dataframe(df_p, use_container_width=True, hide_index=True)
        else:
            st.info("No granted patents found.")
 
    with st.form("opp_form", clear_on_submit=False):
        email         = st.text_input("Your Email Address *")
        patent_title  = st.text_input("Patent Title (exact) *")
        reason        = st.text_area("Grounds for Opposition *", height=140,
                                     placeholder="Describe prior art, obviousness, or other grounds…")
        submitted     = st.form_submit_button("Submit Opposition", use_container_width=True)
 
    if not submitted:
        if st.button("← Back", key="opp_back"):
            clear_guest_nav(); st.rerun()
        return
 
    errors = []
    if not email.strip():         errors.append("Email is required.")
    elif not validate_email(email): errors.append("Please enter a valid email address.")
    if not patent_title.strip():  errors.append("Patent title is required.")
    if not reason.strip():        errors.append("Reason / details are required.")
    elif len(reason.strip()) < 20: errors.append("Please provide at least 20 characters explaining your grounds.")
 
    if errors:
        for e in errors: st.error(e)
        return
 
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO Patents_Opposition (Email, Patent_Title, O_Date, Reason) VALUES (%s,%s,CURDATE(),%s)",
            (email.strip(), patent_title.strip(), reason.strip())
        )
        conn.commit()
        st.success("✅ Opposition submitted successfully. An administrator will review your case.")
        clear_guest_nav()
        st.rerun()
    except Exception as e:
        conn.rollback()
        st.error(f"Failed to submit opposition: {e}")
 
 
# ─── LOGIN ───────────────────────────────────────────────────────────────────
 
def render_login(conn):
    st.markdown("<h1>Sign In</h1>", unsafe_allow_html=True)
    col, _ = st.columns([1.2, 1])
    with col:
        with st.form("login_form"):
            role     = st.selectbox("Login as", ["Admin", "Inventor", "Reviewer"])
            email    = st.text_input("Email Address")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Sign In", use_container_width=True)
 
    if not submitted:
        if st.button("← Back to Guest", key="login_back"):
            clear_guest_nav(); st.rerun()
        return
 
    if not email or not password:
        st.error("Email and password are required."); return
 
    try:
        if role == "Admin":
            if email.strip() == "admin@system.com" and password == "admin123":
                st.session_state.update(logged_in=True, role="Admin", username="Administrator",
                                        show_login=False)
                st.success("Welcome back, Administrator!"); st.rerun()
            else:
                st.error("Invalid admin credentials.")
            return
 
        table = "Inventors" if role == "Inventor" else "Reviewers"
        id_col = "I_ID"     if role == "Inventor" else "R_ID"
        cur = conn.cursor(dictionary=True)
        cur.execute(f"SELECT {id_col}, Name FROM {table} WHERE Email=%s AND Password=%s",
                    (email.strip(), password))
        row = cur.fetchone()
        if not row:
            st.error(f"Invalid {role.lower()} credentials. Check email/password or register first.")
            return
        st.session_state.update(logged_in=True, role=role, user_id=row[id_col],
                                 username=row["Name"], show_login=False)
        st.success(f"Welcome back, {row['Name']}!"); st.rerun()
 
    except Exception as e:
        st.error(f"Login error: {e}")
 
 
# ─── LOGGED-IN SHELL ─────────────────────────────────────────────────────────
 
def render_logged_in_shell(conn):
    role = st.session_state.role
    sidebar_brand(f"{role} Portal")
    with st.sidebar:
        st.markdown(f"**👤 {st.session_state.username}**")
        st.caption(f"Role: {role}")
        st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
 
        if role == "Admin":
            page = st.radio("Navigate", [
                "📊 Overview", "👥 Manage Users", "📋 Assign Reviewers",
                "🔄 Update Status", "🗑️ Delete Records",
                "📜 Status Audit Log", "💰 Costs & Renewals"
            ], label_visibility="collapsed")
        elif role == "Inventor":
            page = st.radio("Navigate", [
                "📊 My Overview", "📋 My Patents",
                "➕ Add Patent", "🔢 Patent Age Calculator"
            ], label_visibility="collapsed")
        else:
            page = st.radio("Navigate", [
                "📊 Reviewer Overview", "📬 Assigned Reviews", "📜 Review History"
            ], label_visibility="collapsed")
 
        st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
 
        # Shared query tools for logged-in users
        st.markdown("**DB Feature Demos**")
        if st.button("📂 Patents by Domain"):
            st.session_state._guest_page = "domain_proc"; st.rerun()
        if st.button("🔗 Join Query"):
            st.session_state._guest_page = "join_view"; st.rerun()
        if st.button("🧩 Nested Query"):
            st.session_state._guest_page = "nested_view"; st.rerun()
        if st.button("📈 Aggregate Query"):
            st.session_state._guest_page = "agg_view"; st.rerun()
 
        st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
        if st.button("🚪 Logout"):
            logout(); st.rerun()
 
    # DB feature pages (reachable from sidebar quick buttons).
    # If the user clicks the role-page radio while a DB feature is open, clear it.
    prev_role_page = st.session_state.get("_role_page_prev", None)
    if page != prev_role_page and st.session_state._guest_page is not None:
        st.session_state["_role_page_prev"] = page
        st.session_state._guest_page = None
        st.rerun()
    st.session_state["_role_page_prev"] = page
 
    gp = st.session_state._guest_page
    if gp == "domain_proc":  domain_procedure_ui(conn); return
    if gp == "join_view":    join_query_view(conn); return
    if gp == "nested_view":  nested_query_view(conn); return
    if gp == "agg_view":     aggregate_query_view(conn); return
 
    if role == "Admin":
        if   "Overview"    in page: admin_overview(conn)
        elif "Manage Users" in page: admin_manage_users(conn)
        elif "Assign"      in page: admin_assign_reviewers(conn)
        elif "Update"      in page: admin_update_patent_status(conn)
        elif "Delete"      in page: admin_delete_records(conn)
        elif "Audit"       in page: admin_audit_log(conn)
        elif "Costs"       in page: admin_costs_renewals(conn)
    elif role == "Inventor":
        if   "Overview"    in page: inventor_overview(conn)
        elif "My Patents"  in page: inventor_my_patents(conn)
        elif "Add"         in page: inventor_add_patent(conn)
        else:                       age_calculator_ui(conn, allow_inventor=True)
    else:
        if   "Overview"    in page: reviewer_overview(conn)
        elif "Assigned"    in page: reviewer_assigned_reviews(conn)
        else:                       reviewer_history(conn)
 
 
# ─── ADMIN: OVERVIEW ─────────────────────────────────────────────────────────
 
def admin_overview(conn):
    st.markdown("<h1>Admin Dashboard</h1>", unsafe_allow_html=True)
 
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Patents",      get_total_patents(conn))
    c2.metric("Granted",            get_active_patents(conn))
    c3.metric("Expired",            get_expired_patents(conn))
    c4.metric("Pending",            get_pending_count(conn))
    c5.metric("Renewals Due (30d)", get_upcoming_renewals(conn))
 
    st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
 
    tab1, tab2, tab3, tab4 = st.tabs(["📋 Patents", "👥 Reviewer Performance", "🗣️ Oppositions", "📊 Analytics"])
 
    with tab1:
        st.caption("Edit cells and click **Save Changes** to update the database.")
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT P_ID, Appl_Name, Filing_Date, Domain, Status, Patent_Type, Title, Description FROM Patents ORDER BY P_ID")
        rows = cur.fetchall() or []
        df = pd.DataFrame(rows)
        if df.empty:
            df = pd.DataFrame(columns=["P_ID","Appl_Name","Filing_Date","Domain","Status","Patent_Type","Title","Description"])
        edited = st.data_editor(df, key="admin_patents_editor", num_rows="dynamic",
                                column_config={"Status": st.column_config.SelectboxColumn(
                                    options=["Pending","Under Review","In Progress","Approved","Rejected","Granted","Expired","Withdrawn"]
                                )})
        if st.button("💾 Save Patent Changes"):
            try:
                cur2 = conn.cursor()
                updated = 0
                for r in edited.to_dict("records"):
                    if not r.get("P_ID"): continue
                    cur2.execute("""
                        UPDATE Patents SET Appl_Name=%s, Filing_Date=%s, Domain=%s,
                            Status=%s, Patent_Type=%s, Title=%s, Description=%s
                        WHERE P_ID=%s
                    """, (r.get("Appl_Name"), r.get("Filing_Date"), r.get("Domain"),
                          r.get("Status"), r.get("Patent_Type"), r.get("Title"),
                          r.get("Description"), r.get("P_ID")))
                    updated += cur2.rowcount
                conn.commit()
                st.success(f"✅ {updated} patent(s) updated. Audit trigger fired on status changes.")
                st.rerun()
            except Exception as e:
                conn.rollback()
                st.error(f"Save failed: {e}")
 
    with tab2:
        df_work = df_from_query(conn, """
            SELECT R.R_ID, R.Name, R.Email, R.Designation,
              SUM(CASE WHEN PR.Review_Status='Completed' THEN 1 ELSE 0 END) AS Completed,
              SUM(CASE WHEN PR.Review_Status <> 'Completed' AND PR.Review_Status IS NOT NULL THEN 1 ELSE 0 END) AS Pending,
              COUNT(PR.P_ID) AS Total
            FROM Reviewers R
            LEFT JOIN Patent_Reviewers PR ON R.R_ID = PR.R_ID
            GROUP BY R.R_ID, R.Name, R.Email, R.Designation
            ORDER BY Total DESC
        """)
        if not df_work.empty:
            fig = px.bar(df_work, x="Name", y=["Completed","Pending"],
                         title="Reviewer Workload", barmode="group",
                         color_discrete_sequence=["#4caf7d","#e8a24a"])
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              font_color="#e8e4dc", title_font_color="#c8a96e",
                              legend=dict(font=dict(color="#e8e4dc")),
                              xaxis=dict(gridcolor="rgba(200,169,110,0.1)"),
                              yaxis=dict(gridcolor="rgba(200,169,110,0.1)"))
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(df_work, use_container_width=True, hide_index=True)
        else:
            st.info("No reviewer assignments yet.")
 
    with tab3:
        df_opp = df_from_query(conn, """
            SELECT O_ID, Email, Patent_Title, O_Date, Reason
            FROM Patents_Opposition ORDER BY O_Date DESC
        """, columns=["O_ID","Email","Patent_Title","O_Date","Reason"])
        if not df_opp.empty:
            st.dataframe(df_opp, use_container_width=True, hide_index=True)
        else:
            st.info("No oppositions filed yet.")
 
    with tab4:
        render_public_stats(conn)
 
 
# ─── ADMIN: MANAGE USERS (NEW) ───────────────────────────────────────────────
 
def admin_manage_users(conn):
    st.markdown("<h1>Manage Users</h1>", unsafe_allow_html=True)
 
    tab1, tab2 = st.tabs(["👨‍🔬 Inventors", "⚖️ Reviewers"])
 
    with tab1:
        df_inv = df_from_query(conn, "SELECT I_ID, Name, Organization, Email, Phone_No FROM Inventors ORDER BY I_ID")
        if not df_inv.empty:
            st.dataframe(df_inv, use_container_width=True, hide_index=True)
        else:
            st.info("No inventors registered.")
 
    with tab2:
        df_rev = df_from_query(conn, "SELECT R_ID, Name, Designation, Organisation, Email, Is_Active FROM Reviewers ORDER BY R_ID")
        if not df_rev.empty:
            edited_rev = st.data_editor(df_rev, key="reviewer_editor", use_container_width=True,
                                        column_config={"Is_Active": st.column_config.CheckboxColumn("Active")})
            if st.button("💾 Save Reviewer Changes"):
                try:
                    cur = conn.cursor()
                    for r in edited_rev.to_dict("records"):
                        if not r.get("R_ID"): continue
                        cur.execute("UPDATE Reviewers SET Is_Active=%s WHERE R_ID=%s",
                                    (bool(r.get("Is_Active")), r.get("R_ID")))
                    conn.commit()
                    st.success("✅ Reviewer records updated."); st.rerun()
                except Exception as e:
                    conn.rollback(); st.error(f"Update failed: {e}")
        else:
            st.info("No reviewers registered.")
 
 
# ─── ADMIN: ASSIGN REVIEWERS ─────────────────────────────────────────────────
 
def admin_assign_reviewers(conn):
    st.markdown("<h1>Assign Reviewers to Patent</h1>", unsafe_allow_html=True)
 
    patents = get_patent_list(conn)
    if not patents:
        st.info("No patents in the system."); return
 
    patent_map = {f"[{p['Status']}] {p['Title']} (ID:{p['P_ID']})": p['P_ID'] for p in patents}
    sel_label  = st.selectbox("Select Patent", list(patent_map.keys()))
    p_id       = patent_map[sel_label]
 
    reviewers_df = df_from_query(conn,
        "SELECT R_ID, Name, Email, Designation FROM Reviewers WHERE Is_Active=TRUE ORDER BY Name",
        columns=["R_ID","Name","Email","Designation"])
 
    if reviewers_df.empty:
        st.warning("No active reviewers available. Register a reviewer first."); return
 
    rev_options = {f"{r['Name']} — {r['Designation']} ({r['Email']})": r['R_ID']
                   for _, r in reviewers_df.iterrows()}
    chosen = st.multiselect("Select reviewers to assign", list(rev_options.keys()))
 
    if st.button("✅ Assign Selected Reviewers"):
        if not chosen:
            st.warning("Please select at least one reviewer."); return
        try:
            cur = conn.cursor()
            assigned, skipped = 0, 0
            for ch in chosen:
                r_id = rev_options[ch]
                cur.execute("SELECT COUNT(*) FROM Patent_Reviewers WHERE P_ID=%s AND R_ID=%s", (p_id, r_id))
                if cur.fetchone()[0] > 0:
                    skipped += 1; continue
                cur.execute("""
                    INSERT INTO Patent_Reviewers (P_ID, R_ID, Reviewer_Name, Assignment_Date, Review_Status)
                    VALUES (%s, %s, (SELECT Name FROM Reviewers WHERE R_ID=%s), CURDATE(), 'Assigned')
                """, (p_id, r_id, r_id))
                assigned += 1
            conn.commit()
            msg = f"✅ Assigned {assigned} reviewer(s)."
            if skipped: msg += f" {skipped} already assigned (skipped)."
            st.success(msg); st.rerun()
        except Exception as e:
            conn.rollback(); st.error(f"Assignment failed: {e}")
 
    st.markdown("**Current Assignments for this Patent:**")
    df_asgn = df_from_query(conn, """
        SELECT PR.R_ID, PR.Reviewer_Name, PR.Assignment_Date, PR.Review_Status, PR.Review_Date, PR.Decision
        FROM Patent_Reviewers PR WHERE PR.P_ID=%s ORDER BY PR.Assignment_Date DESC
    """, params=(p_id,))
    if not df_asgn.empty:
        st.dataframe(df_asgn, use_container_width=True, hide_index=True)
    else:
        st.info("No reviewers assigned to this patent yet.")
 
 
# ─── ADMIN: UPDATE STATUS ────────────────────────────────────────────────────
 
def admin_update_patent_status(conn):
    st.markdown("<h1>Update Patent Status</h1>", unsafe_allow_html=True)
 
    patents = get_patent_list(conn)
    if not patents:
        st.info("No patents found."); return
 
    patent_map  = {f"[{p['Status']}] {p['Title']} (ID:{p['P_ID']})": p['P_ID'] for p in patents}
    sel_label   = st.selectbox("Select Patent", list(patent_map.keys()))
    p_id        = patent_map[sel_label]
 
    cur = conn.cursor()
    cur.execute("SELECT Status, Title, Filing_Date FROM Patents WHERE P_ID=%s", (p_id,))
    row = cur.fetchone()
    if not row:
        st.error("Patent not found."); return
    cur_status, title, filing = row
 
    st.markdown(f"""
    <div class="card" style="margin-bottom:1rem;">
        <p style="color:#8899aa; font-size:0.82rem; margin:0 0 4px;">Selected Patent</p>
        <p style="color:#e8e4dc; font-size:1.05rem; font-weight:600; margin:0 0 4px;">{title}</p>
        <p style="color:#8899aa; font-size:0.82rem; margin:0;">Filed: {filing} &nbsp;|&nbsp; Current Status: {cur_status}</p>
    </div>
    """, unsafe_allow_html=True)
 
    new_status = st.selectbox("Set New Status",
        ["Pending","Under Review","In Progress","Approved","Rejected","Granted","Expired","Withdrawn"],
        index=["Pending","Under Review","In Progress","Approved","Rejected","Granted","Expired","Withdrawn"]
              .index(cur_status) if cur_status in ["Pending","Under Review","In Progress","Approved","Rejected","Granted","Expired","Withdrawn"] else 0)
 
    if new_status == cur_status:
        st.info("Select a different status to update.")
        return
 
    if st.button(f"🔄 Change Status → {new_status}"):
        try:
            cur2 = conn.cursor()
            cur2.execute("UPDATE Patents SET Status=%s WHERE P_ID=%s", (new_status, p_id))
            conn.commit()
            st.success(f"✅ Status updated to **{new_status}**. Audit trigger logged this change.")
            st.rerun()
        except Exception as e:
            conn.rollback(); st.error(f"Update failed: {e}")
 
 
# ─── ADMIN: DELETE RECORDS ───────────────────────────────────────────────────
 
def admin_delete_records(conn):
    st.markdown("<h1>Delete Records</h1>", unsafe_allow_html=True)
    st.warning("⚠️ Deletions are permanent. Cascading FKs will remove linked data.")
 
    delete_option = st.selectbox("Select Record Type to Delete", [
        "Delete Patent", "Delete Inventor", "Delete Reviewer",
        "Delete Review Assignment", "Delete Opposition", "Delete Renewal", "Delete Cost Entry"
    ])
 
    st.markdown('<div class="danger-zone">', unsafe_allow_html=True)
 
    if delete_option == "Delete Patent":
        df = df_from_query(conn, "SELECT P_ID, Title, Status FROM Patents ORDER BY P_ID")
        if df.empty: st.info("No patents."); return
        opts = {f"[{r['Status']}] {r['Title']} (ID:{r['P_ID']})": r['P_ID'] for _, r in df.iterrows()}
        sel = st.selectbox("Select Patent", list(opts.keys()))
        p_id = opts[sel]
        if st.button("🗑️ Delete Patent Permanently"):
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM Patents WHERE P_ID=%s", (p_id,))
                conn.commit(); st.success(f"Patent deleted (cascaded)."); st.rerun()
            except Exception as e:
                conn.rollback(); st.error(f"Delete failed: {e}")
 
    elif delete_option == "Delete Inventor":
        df = df_from_query(conn, "SELECT I_ID, Name, Email FROM Inventors ORDER BY I_ID")
        if df.empty: st.info("No inventors."); return
        opts = {f"{r['Name']} ({r['Email']}) [ID:{r['I_ID']}]": r['I_ID'] for _, r in df.iterrows()}
        sel = st.selectbox("Select Inventor", list(opts.keys()))
        i_id = opts[sel]
        if st.button("🗑️ Delete Inventor"):
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM Inventors WHERE I_ID=%s", (i_id,))
                conn.commit(); st.success("Inventor deleted."); st.rerun()
            except Exception as e:
                conn.rollback(); st.error(f"Delete failed: {e}")
 
    elif delete_option == "Delete Reviewer":
        df = df_from_query(conn, "SELECT R_ID, Name, Email FROM Reviewers ORDER BY R_ID")
        if df.empty: st.info("No reviewers."); return
        opts = {f"{r['Name']} ({r['Email']}) [ID:{r['R_ID']}]": r['R_ID'] for _, r in df.iterrows()}
        sel = st.selectbox("Select Reviewer", list(opts.keys()))
        r_id = opts[sel]
        if st.button("🗑️ Delete Reviewer"):
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM Reviewers WHERE R_ID=%s", (r_id,))
                conn.commit(); st.success("Reviewer deleted."); st.rerun()
            except Exception as e:
                conn.rollback(); st.error(f"Delete failed: {e}")
 
    elif delete_option == "Delete Review Assignment":
        df = df_from_query(conn, """
            SELECT PR.P_ID, P.Title, PR.R_ID, PR.Reviewer_Name, PR.Review_Status
            FROM Patent_Reviewers PR JOIN Patents P ON PR.P_ID=P.P_ID ORDER BY P.Title
        """)
        if df.empty: st.info("No assignments."); return
        opts = {f"{r['Title']} → {r['Reviewer_Name']} [{r['Review_Status']}]": (r['P_ID'], r['R_ID'])
                for _, r in df.iterrows()}
        sel = st.selectbox("Select Assignment", list(opts.keys()))
        p_id, r_id = opts[sel]
        if st.button("🗑️ Delete Assignment"):
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM Patent_Reviewers WHERE P_ID=%s AND R_ID=%s", (p_id, r_id))
                conn.commit(); st.success("Assignment deleted."); st.rerun()
            except Exception as e:
                conn.rollback(); st.error(f"Delete failed: {e}")
 
    elif delete_option == "Delete Opposition":
        df = df_from_query(conn, "SELECT O_ID, Email, Patent_Title, O_Date FROM Patents_Opposition ORDER BY O_Date DESC")
        if df.empty: st.info("No oppositions."); return
        opts = {f"[{r['O_Date']}] {r['Patent_Title']} — {r['Email']} (ID:{r['O_ID']})": r['O_ID']
                for _, r in df.iterrows()}
        sel = st.selectbox("Select Opposition", list(opts.keys()))
        o_id = opts[sel]
        if st.button("🗑️ Delete Opposition"):
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM Patents_Opposition WHERE O_ID=%s", (o_id,))
                conn.commit(); st.success("Opposition deleted."); st.rerun()
            except Exception as e:
                conn.rollback(); st.error(f"Delete failed: {e}")
 
    elif delete_option == "Delete Renewal":
        df = df_from_query(conn, """
            SELECT RN.R_No, RN.P_ID, P.Title, RN.R_Date, RN.Fee_Status, RN.Expiry_Date
            FROM Renewals RN JOIN Patents P ON RN.P_ID=P.P_ID ORDER BY RN.Expiry_Date DESC
        """)
        if df.empty: st.info("No renewals."); return
        opts = {f"{r['Title']} — Renewal #{r['R_No']} ({r['Fee_Status']})": r['R_No']
                for _, r in df.iterrows()}
        sel = st.selectbox("Select Renewal", list(opts.keys()))
        r_no = opts[sel]
        if st.button("🗑️ Delete Renewal"):
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM Renewals WHERE R_No=%s", (r_no,))
                conn.commit(); st.success("Renewal deleted."); st.rerun()
            except Exception as e:
                conn.rollback(); st.error(f"Delete failed: {e}")
 
    elif delete_option == "Delete Cost Entry":
        df = df_from_query(conn, """
            SELECT C.Cost_ID, P.Title, C.Cost_Type, C.Amount, C.Date_Paid
            FROM Costs C JOIN Patents P ON C.P_ID=P.P_ID ORDER BY C.Date_Paid DESC
        """)
        if df.empty: st.info("No cost entries."); return
        opts = {f"{r['Title']} — {r['Cost_Type']} ₹{r['Amount']} (ID:{r['Cost_ID']})": r['Cost_ID']
                for _, r in df.iterrows()}
        sel = st.selectbox("Select Cost Entry", list(opts.keys()))
        cost_id = opts[sel]
        if st.button("🗑️ Delete Cost Entry"):
            try:
                cur = conn.cursor()
                cur.execute("DELETE FROM Costs WHERE Cost_ID=%s", (cost_id,))
                conn.commit(); st.success("Cost entry deleted."); st.rerun()
            except Exception as e:
                conn.rollback(); st.error(f"Delete failed: {e}")
 
    st.markdown('</div>', unsafe_allow_html=True)
 
 
# ─── ADMIN: AUDIT LOG (NEW) ──────────────────────────────────────────────────
 
def admin_audit_log(conn):
    st.markdown("<h1>Status Audit Log</h1>", unsafe_allow_html=True)
    st.caption("Automatically recorded by the `after_patent_status_update` trigger.")
    try:
        df = df_from_query(conn, """
            SELECT A.LogID, A.P_ID, P.Title, A.Old_Status, A.New_Status, A.Changed_By, A.Changed_At
            FROM Patent_Status_Audit A
            LEFT JOIN Patents P ON A.P_ID = P.P_ID
            ORDER BY A.Changed_At DESC
        """)
        if not df.empty:
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No status changes recorded yet. Update a patent's status to generate an audit entry.")
    except Exception as e:
        st.error(f"Could not load audit log: {e}")
 
 
# ─── ADMIN: COSTS & RENEWALS (NEW) ───────────────────────────────────────────
 
def admin_costs_renewals(conn):
    st.markdown("<h1>Costs & Renewals</h1>", unsafe_allow_html=True)
 
    tab1, tab2 = st.tabs(["💰 Costs", "🔄 Renewals"])
 
    with tab1:
        df_c = df_from_query(conn, """
            SELECT C.Cost_ID, P.P_ID, P.Title, C.Cost_Type, C.Amount, C.Date_Paid
            FROM Costs C JOIN Patents P ON C.P_ID=P.P_ID ORDER BY C.Date_Paid DESC
        """)
        if not df_c.empty:
            total = df_c["Amount"].sum()
            st.metric("Total Cost Recorded", f"₹ {total:,.2f}")
            st.dataframe(df_c, use_container_width=True, hide_index=True)
        else:
            st.info("No cost entries yet.")
 
        st.markdown("**Add Cost Entry**")
        patents = get_patent_list(conn)
        if patents:
            p_map = {f"{p['Title']} (ID:{p['P_ID']})": p['P_ID'] for p in patents}
            with st.form("add_cost"):
                sel_p = st.selectbox("Patent", list(p_map.keys()))
                c_type = st.selectbox("Cost Type", ["Filing Fee","Search Fee","Issue Fee","Maintenance Fee","Other"])
                amount = st.number_input("Amount (₹)", min_value=0.01, step=100.0)
                paid_date = st.date_input("Date Paid", value=date.today())
                if st.form_submit_button("Add Cost Entry"):
                    try:
                        cur = conn.cursor()
                        cur.execute("INSERT INTO Costs (P_ID, Cost_Type, Amount, Date_Paid) VALUES (%s,%s,%s,%s)",
                                    (p_map[sel_p], c_type, amount, paid_date.isoformat()))
                        conn.commit(); st.success("Cost entry added."); st.rerun()
                    except Exception as e:
                        conn.rollback(); st.error(f"Failed: {e}")
 
    with tab2:
        df_r = df_from_query(conn, """
            SELECT RN.R_No, P.Title, RN.R_Date, RN.Fee_Status, RN.Expiry_Date,
                   CASE WHEN RN.Expiry_Date < CURDATE() THEN 'Overdue'
                        WHEN RN.Expiry_Date <= DATE_ADD(CURDATE(), INTERVAL 30 DAY) THEN 'Due Soon'
                        ELSE 'OK' END AS Alert
            FROM Renewals RN JOIN Patents P ON RN.P_ID=P.P_ID ORDER BY RN.Expiry_Date
        """)
        if not df_r.empty:
            overdue = df_r[df_r["Alert"] == "Overdue"]
            due_soon = df_r[df_r["Alert"] == "Due Soon"]
            if not overdue.empty:
                st.error(f"🚨 {len(overdue)} renewal(s) are overdue!")
            if not due_soon.empty:
                st.warning(f"⚠️ {len(due_soon)} renewal(s) due within 30 days.")
            st.dataframe(df_r, use_container_width=True, hide_index=True)
        else:
            st.info("No renewals recorded yet.")
 
        st.markdown("**Add Renewal Record**")
        patents = get_patent_list(conn)
        if patents:
            p_map = {f"{p['Title']} (ID:{p['P_ID']})": p['P_ID'] for p in patents}
            with st.form("add_renewal"):
                sel_p     = st.selectbox("Patent", list(p_map.keys()))
                r_date    = st.date_input("Renewal Date", value=date.today())
                fee_stat  = st.selectbox("Fee Status", ["First Renewal Paid","Second Renewal Paid","Third Renewal Paid","Pending","Overdue"])
                exp_date  = st.date_input("Expiry Date")
                if st.form_submit_button("Add Renewal"):
                    if exp_date <= r_date:
                        st.error("Expiry date must be after renewal date.")
                    else:
                        try:
                            cur = conn.cursor()
                            cur.execute("INSERT INTO Renewals (P_ID, R_Date, Fee_Status, Expiry_Date) VALUES (%s,%s,%s,%s)",
                                        (p_map[sel_p], r_date.isoformat(), fee_stat, exp_date.isoformat()))
                            conn.commit(); st.success("Renewal added."); st.rerun()
                        except Exception as e:
                            conn.rollback(); st.error(f"Failed: {e}")
 
 
# ─── PATENT AGE CALCULATOR ───────────────────────────────────────────────────
 
def age_calculator_ui(conn, allow_inventor=False):
    st.markdown("<h1>Patent Age Calculator</h1>", unsafe_allow_html=True)
 
    if allow_inventor and st.session_state.get("role") == "Inventor" and st.session_state.get("user_id"):
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT P.P_ID, P.Title, P.Filing_Date FROM Patents P
            JOIN Inventor_Patents IP ON P.P_ID = IP.P_ID
            WHERE IP.I_ID = %s ORDER BY P.Title
        """, (st.session_state.user_id,))
        patents = cur.fetchall()
        if not patents:
            st.info("You have no patents yet. Add a patent first."); return
    else:
        patents = get_patent_list(conn)
        if not patents:
            st.info("No patents available."); return
 
    mapping = {f"{p['Title']} (ID:{p['P_ID']})": p for p in patents}
    selected = st.selectbox("Select Patent", list(mapping.keys()))
    rec      = mapping[selected]
    filing   = rec.get("Filing_Date")
 
    if not filing:
        st.error("Filing date missing for this patent."); return
 
    if isinstance(filing, str):
        try:   filing_date = datetime.strptime(filing, "%Y-%m-%d").date()
        except: st.error("Invalid filing date format."); return
    elif isinstance(filing, datetime): filing_date = filing.date()
    elif isinstance(filing, date):     filing_date = filing
    else:
        st.error("Unrecognized filing date format."); return
 
    today  = date.today()
    if filing_date > today:
        st.error("Filing date is in the future. Please check the record."); return
 
    years   = today.year  - filing_date.year
    months  = today.month - filing_date.month
    days_r  = today.day   - filing_date.day
    if days_r  < 0: months -= 1
    if months  < 0: years  -= 1; months += 12
    total_days = (today - filing_date).days
 
    # Also call the SQL function
    sql_age = None
    try:
        cur2 = conn.cursor()
        cur2.execute("SELECT GetPatentAge(%s)", (filing_date.isoformat(),))
        row = cur2.fetchone()
        if row: sql_age = float(row[0])
    except Exception:
        pass
 
    st.markdown(f"""
    <div class="card">
        <h3 style="color:#c8a96e; margin-top:0;">{rec['Title']}</h3>
        <p style="color:#8899aa; margin:0 0 1rem;">Filed: {filing_date.isoformat()}</p>
        <div style="display:flex; gap:2rem; flex-wrap:wrap;">
            <div><span style="font-size:2.5rem; font-family:'Playfair Display',serif; color:#e8e4dc;">{years}</span>
                 <span style="color:#8899aa; font-size:0.9rem;"> yrs</span></div>
            <div><span style="font-size:2.5rem; font-family:'Playfair Display',serif; color:#e8e4dc;">{months}</span>
                 <span style="color:#8899aa; font-size:0.9rem;"> mos</span></div>
            <div><span style="font-size:2.5rem; font-family:'Playfair Display',serif; color:#e8e4dc;">{total_days:,}</span>
                 <span style="color:#8899aa; font-size:0.9rem;"> days total</span></div>
            {"" if sql_age is None else f'<div><span style="font-size:2.5rem; font-family:Playfair Display,serif; color:#c8a96e;">{sql_age:.2f}</span><span style="color:#8899aa; font-size:0.9rem;"> yrs (SQL fn)</span></div>'}
        </div>
    </div>
    """, unsafe_allow_html=True)
 
 
# ─── DOMAIN PROCEDURE ────────────────────────────────────────────────────────
 
def domain_procedure_ui(conn):
    st.markdown("<h1>Get Patents by Domain</h1>", unsafe_allow_html=True)
    st.caption("Calls the stored procedure `GetPatentsByDomain`.")
 
    domains = get_domains(conn)
    if not domains:
        st.info("No domains found."); return
 
    selected_domain = st.selectbox("Select Domain", domains)
    if st.button("▶ Run Procedure"):
        cur = conn.cursor()
        try:
            cur.callproc("GetPatentsByDomain", [selected_domain])
            results, cols = [], None
            for result in cur.stored_results():
                results = result.fetchall()
                cols = [c[0] for c in result.description] if result.description else None
            if results:
                df = pd.DataFrame(results, columns=cols) if cols else pd.DataFrame(results)
                st.success(f"Found {len(df)} patent(s) in domain: **{selected_domain}**")
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info(f"No patents found in domain: {selected_domain}")
        except Exception:
            # Graceful fallback
            df = df_from_query(conn,
                "SELECT P_ID, Title, Appl_Name, Filing_Date, Status FROM Patents WHERE Domain=%s ORDER BY Filing_Date DESC",
                (selected_domain,))
            if not df.empty:
                st.success(f"Found {len(df)} patent(s) (via fallback query).")
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.info(f"No patents found in domain: {selected_domain}")
 
    if st.button("← Back", key="domain_back"):
        clear_guest_nav(); st.rerun()
 
 
# ─── JOIN QUERY VIEWER ───────────────────────────────────────────────────────
 
def join_query_view(conn):
    st.markdown("<h1>Join Query Viewer</h1>", unsafe_allow_html=True)
    st.caption("Patents joined with their assigned reviewers and review status.")
    try:
        df = df_from_query(conn, """
            SELECT PR.P_ID, P.Title AS Patent, PR.R_ID AS Reviewer_ID,
                   R.Name AS Reviewer, R.Designation, PR.Review_Status, PR.Decision
            FROM Patent_Reviewers PR
            JOIN Patents P ON PR.P_ID = P.P_ID
            JOIN Reviewers R ON PR.R_ID = R.R_ID
            ORDER BY P.Title
        """)
        if df.empty: st.info("No join rows to display.")
        else:
            st.success(f"{len(df)} result(s) returned.")
            st.dataframe(df, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Join query failed: {e}")
    if st.button("← Back", key="join_back"):
        clear_guest_nav(); st.rerun()
 
 
# ─── NESTED QUERY VIEWER ─────────────────────────────────────────────────────
 
def nested_query_view(conn):
    st.markdown("<h1>Nested Query Viewer</h1>", unsafe_allow_html=True)
    st.caption("Reviewers who have reviewed at least one **Granted** patent (nested subquery).")
    try:
        df = df_from_query(conn, """
            SELECT DISTINCT R.R_ID, R.Name, R.Email, R.Designation
            FROM Reviewers R
            WHERE R.R_ID IN (
                SELECT PR.R_ID FROM Patent_Reviewers PR
                WHERE PR.P_ID IN (SELECT P_ID FROM Patents WHERE Status='Granted')
            )
            ORDER BY R.Name
        """)
        if df.empty: st.info("No results — no reviewer has reviewed a Granted patent yet.")
        else:
            st.success(f"{len(df)} reviewer(s) match.")
            st.dataframe(df, use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Nested query failed: {e}")
    if st.button("← Back", key="nested_back"):
        clear_guest_nav(); st.rerun()
 
 
# ─── AGGREGATE QUERY VIEWER ──────────────────────────────────────────────────
 
def aggregate_query_view(conn):
    st.markdown("<h1>Aggregate Query Viewer</h1>", unsafe_allow_html=True)
    st.caption("Patents with **2 or more paid renewals** (GROUP BY + HAVING aggregate).")
    try:
        df = df_from_query(conn, """
            SELECT P_ID, COUNT(R_No) AS PaidRenewals
            FROM Renewals WHERE Fee_Status LIKE '%Paid%'
            GROUP BY P_ID HAVING COUNT(R_No) >= 2
        """, columns=["P_ID","PaidRenewals"])
        if df.empty:
            st.info("No patents with 2+ paid renewals found.")
        else:
            p_ids = df["P_ID"].tolist()
            if p_ids:
                placeholder = ",".join(["%s"] * len(p_ids))
                cur = conn.cursor()
                cur.execute(f"SELECT P_ID, Title FROM Patents WHERE P_ID IN ({placeholder})", tuple(p_ids))
                titles_map = {t[0]: t[1] for t in cur.fetchall()}
                df["Title"] = df["P_ID"].map(titles_map)
            st.success(f"{len(df)} patent(s) match.")
            st.dataframe(df[["P_ID","Title","PaidRenewals"]], use_container_width=True, hide_index=True)
    except Exception as e:
        st.error(f"Aggregate query failed: {e}")
    if st.button("← Back", key="agg_back"):
        clear_guest_nav(); st.rerun()
 
 
# ─── INVENTOR PAGES ──────────────────────────────────────────────────────────
 
def inventor_overview(conn):
    inv_id = st.session_state.user_id
    st.markdown(f"<h1>Welcome, {st.session_state.username}</h1>", unsafe_allow_html=True)
 
    if not inv_id:
        st.error("Session error — please log in again."); return
 
    cur = conn.cursor()
    cur.execute("SELECT COUNT(DISTINCT IP.P_ID) FROM Inventor_Patents IP WHERE IP.I_ID = %s", (inv_id,))
    total = cur.fetchone()[0]
 
    cur.execute("SELECT COUNT(DISTINCT IP.P_ID) FROM Inventor_Patents IP JOIN Patents P ON IP.P_ID=P.P_ID WHERE IP.I_ID=%s AND P.Status='Granted'", (inv_id,))
    granted = cur.fetchone()[0]
 
    cur.execute("SELECT COUNT(DISTINCT IP.P_ID) FROM Inventor_Patents IP JOIN Patents P ON IP.P_ID=P.P_ID WHERE IP.I_ID=%s AND P.Status='Pending'", (inv_id,))
    pending = cur.fetchone()[0]
 
    c1, c2, c3 = st.columns(3)
    c1.metric("My Patents", total)
    c2.metric("Granted",    granted)
    c3.metric("Pending",    pending)
 
    st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
    inventor_my_patents(conn)
 
 
def inventor_my_patents(conn):
    if not st.session_state.user_id:
        st.info("No active inventor session."); return
    inv_id = st.session_state.user_id
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT P.P_ID, P.Title, P.Status, P.Filing_Date, P.Domain, P.Patent_Type, P.Appl_Name
        FROM Patents P
        JOIN Inventor_Patents IP ON P.P_ID = IP.P_ID
        WHERE IP.I_ID = %s ORDER BY P.Filing_Date DESC
    """, (inv_id,))
    rows = cur.fetchall() or []
    if not rows:
        st.info("You haven't filed any patents yet. Use **Add Patent** to get started.")
        return
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
 
    # Patent details expander
    p_map = {f"{r['Title']} (ID:{r['P_ID']})": r['P_ID'] for r in rows}
    sel = st.selectbox("View Patent Details", list(p_map.keys()), key="inv_detail_sel")
    p_id = p_map[sel]
    with st.expander("📋 Patent Details & Review History"):
        df_rev = df_from_query(conn, """
            SELECT PR.Reviewer_Name, PR.Assignment_Date, PR.Review_Status,
                   PR.Review_Date, PR.Decision, PR.Comments
            FROM Patent_Reviewers PR WHERE PR.P_ID=%s
        """, params=(p_id,))
        if not df_rev.empty:
            st.dataframe(df_rev, use_container_width=True, hide_index=True)
        else:
            st.info("No reviewer assigned to this patent yet.")
 
 
def inventor_add_patent(conn):
    st.markdown("<h1>File a New Patent</h1>", unsafe_allow_html=True)
 
    if not st.session_state.user_id:
        st.error("Session error — please log in again."); return
 
    with st.form("add_patent", clear_on_submit=False):
        title        = st.text_input("Patent Title *")
        description  = st.text_area("Abstract / Description *", height=130,
                                     placeholder="Describe the invention clearly…")
        c1, c2 = st.columns(2)
        domain       = c1.text_input("Technical Domain *", placeholder="e.g. Biotechnology, AI, Quantum Computing")
        patent_type  = c2.selectbox("Patent Type *", ["Utility", "Design", "Plant"])
        c3, c4 = st.columns(2)
        filing_date  = c3.date_input("Filing Date *", value=date.today())
        appl_name    = c4.text_input("Applicant Name / Organisation *")
        submitted    = st.form_submit_button("📄 Submit Patent Application", use_container_width=True)
 
    if not submitted: return
 
    errors = []
    if not title.strip():       errors.append("Patent Title is required.")
    if not description.strip(): errors.append("Description is required.")
    elif len(description.strip()) < 30: errors.append("Description must be at least 30 characters.")
    if not domain.strip():      errors.append("Technical Domain is required.")
    if not appl_name.strip():   errors.append("Applicant Name is required.")
    if filing_date > date.today(): errors.append("Filing date cannot be in the future.")
 
    if errors:
        for e in errors: st.error(e)
        return
 
    try:
        cur = conn.cursor()
        # Duplicate title check
        cur.execute("SELECT COUNT(*) FROM Patents WHERE Title=%s", (title.strip(),))
        if cur.fetchone()[0] > 0:
            st.warning("⚠️ A patent with this exact title already exists. Please verify.")
        cur.execute("""
            INSERT INTO Patents (Appl_Name, Filing_Date, Domain, Status, Patent_Type, Title, Description)
            VALUES (%s, %s, %s, 'Pending', %s, %s, %s)
        """, (appl_name.strip(), filing_date.isoformat(), domain.strip(),
              patent_type, title.strip(), description.strip()))
        new_p_id = cur.lastrowid
        cur.execute("INSERT INTO Inventor_Patents (I_ID, P_ID) VALUES (%s, %s)",
                    (st.session_state.user_id, new_p_id))
        conn.commit()
        st.success(f"✅ Patent filed successfully! Patent ID: **P-{new_p_id}**. Status set to Pending.")
        st.rerun()
    except Exception as e:
        conn.rollback()
        st.error(f"Failed to file patent: {e}")
 
 
# ─── REVIEWER PAGES ──────────────────────────────────────────────────────────
 
def reviewer_overview(conn):
    r_id = st.session_state.user_id
    st.markdown(f"<h1>Welcome, {st.session_state.username}</h1>", unsafe_allow_html=True)
 
    if not r_id:
        st.error("Session error."); return
 
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM Patent_Reviewers WHERE R_ID=%s", (r_id,))
    total = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM Patent_Reviewers WHERE R_ID=%s AND Review_Status='Completed'", (r_id,))
    done = cur.fetchone()[0]
 
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Assigned",  total)
    c2.metric("Completed",       done)
    c3.metric("Pending",         total - done)
 
    st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
    reviewer_assigned_reviews(conn)
 
 
def reviewer_assigned_reviews(conn):
    if not st.session_state.user_id:
        st.info("No reviewer session."); return
    r_id = st.session_state.user_id
    cur = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT PR.P_ID, P.Title, P.Domain, P.Status AS PatentStatus,
               PR.Assignment_Date, PR.Review_Status, PR.Review_Date, PR.Decision, PR.Comments
        FROM Patent_Reviewers PR
        JOIN Patents P ON PR.P_ID = P.P_ID
        WHERE PR.R_ID = %s ORDER BY PR.Assignment_Date DESC
    """, (r_id,))
    rows = cur.fetchall() or []
 
    if not rows:
        st.info("No patents assigned to you yet."); return
 
    pending = [r for r in rows if r.get("Review_Status") != "Completed"]
    completed = [r for r in rows if r.get("Review_Status") == "Completed"]
 
    st.metric("Pending Reviews", len(pending))
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
 
    if pending:
        st.markdown('<hr class="styled-hr">', unsafe_allow_html=True)
        st.markdown("### Submit a Review")
        opts = {f"{p['Title']} (P:{p['P_ID']})": p for p in pending}
        sel  = st.selectbox("Select pending patent", list(opts.keys()))
        rec  = opts[sel]
 
        with st.form("review_submit", clear_on_submit=True):
            decision = st.selectbox("Decision *", ["Approved", "Rejected", "Needs Revision"])
            comments = st.text_area("Review Comments *", height=120,
                                    placeholder="Provide detailed justification…")
            submit   = st.form_submit_button("Submit Review", use_container_width=True)
 
        if submit:
            if not comments.strip():
                st.error("Comments are required before submitting a review."); return
            if len(comments.strip()) < 15:
                st.error("Please provide at least 15 characters in your comments."); return
            try:
                cur2 = conn.cursor()
                cur2.execute("""
                    UPDATE Patent_Reviewers
                    SET Review_Status='Completed', Decision=%s, Comments=%s, Review_Date=CURDATE()
                    WHERE P_ID=%s AND R_ID=%s
                """, (decision, comments.strip(), rec['P_ID'], r_id))
                # Map decisions to patent status
                status_map = {"Approved": "Approved", "Rejected": "Rejected", "Needs Revision": "In Progress"}
                cur2.execute("UPDATE Patents SET Status=%s WHERE P_ID=%s",
                             (status_map[decision], rec['P_ID']))
                conn.commit()
                st.success(f"✅ Review submitted. Patent status updated to **{status_map[decision]}**.")
                st.rerun()
            except Exception as e:
                conn.rollback(); st.error(f"Failed to submit review: {e}")
    else:
        st.success("🎉 All assigned reviews are complete!")
 
 
def reviewer_history(conn):
    if not st.session_state.user_id:
        st.info("No reviewer session."); return
    r_id = st.session_state.user_id
    cur  = conn.cursor(dictionary=True)
    cur.execute("""
        SELECT PR.P_ID, P.Title, P.Domain, PR.Assignment_Date, PR.Review_Status,
               PR.Review_Date, PR.Decision, PR.Comments
        FROM Patent_Reviewers PR
        JOIN Patents P ON PR.P_ID = P.P_ID
        WHERE PR.R_ID = %s AND PR.Review_Status = 'Completed'
        ORDER BY PR.Review_Date DESC
    """, (r_id,))
    rows = cur.fetchall() or []
    st.markdown("<h1>Review History</h1>", unsafe_allow_html=True)
    if not rows:
        st.info("No completed reviews yet.")
        return
    st.metric("Completed Reviews", len(rows))
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)
 
    # Decision breakdown chart
    dec_counts = df["Decision"].value_counts().reset_index()
    dec_counts.columns = ["Decision", "Count"]
    color_map = {"Approved": "#4caf7d", "Rejected": "#e05c5c", "Needs Revision": "#e8a24a"}
    fig = px.pie(dec_counts, names="Decision", values="Count", title="My Decision Breakdown",
                 color="Decision", color_discrete_map=color_map, hole=0.4)
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", font_color="#e8e4dc",
                      title_font_color="#c8a96e")
    st.plotly_chart(fig, use_container_width=True)
 
 
# ─── LOGOUT ──────────────────────────────────────────────────────────────────
 
def logout():
    for k in list(st.session_state.keys()):
        del st.session_state[k]
    init_state()
 
 
# ─── MAIN ────────────────────────────────────────────────────────────────────
 
def main():
    conn = get_db_connection()
    if not conn:
        st.markdown("""
        <div style="padding:3rem; text-align:center;">
            <h2 style="color:#e05c5c;">⚠️ Database Unreachable</h2>
            <p style="color:#8899aa;">Check your MySQL server is running and credentials match in <code>app.py</code>.</p>
        </div>
        """, unsafe_allow_html=True)
        return
 
    if not st.session_state.logged_in:
        render_guest_shell(conn)
    else:
        render_logged_in_shell(conn)
 
    conn.close()
 
 
if __name__ == "__main__":
    main()
