import streamlit as st
import sqlite3
import pandas as pd
import altair as alt
from contextlib import contextmanager

# =============================================================================
# DATABASE LAYER
# =============================================================================

DB_PATH = "uniflow.db"

@contextmanager
def get_db_connection():
    """Context manager for safe database connections."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Initialize the database with required tables."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Tasks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_name TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'To Do'
            )
        """)
        # Grades table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS grades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_name TEXT NOT NULL,
                credits INTEGER NOT NULL,
                grade REAL NOT NULL
            )
        """)
        conn.commit()

# --- Task Functions ---
def add_task(task_name: str):
    """Add a new task with 'To Do' status."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (task_name, status) VALUES (?, 'To Do')", (task_name,))
        conn.commit()

def get_all_tasks():
    """Retrieve all tasks from the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, task_name, status FROM tasks ORDER BY id")
        return cursor.fetchall()

def update_task_status(task_id: int, new_status: str):
    """Update the status of a task."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (new_status, task_id))
        conn.commit()

def delete_task(task_id: int):
    """Delete a task by ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()

# --- Grade Functions ---
def add_grade(course_name: str, credits: int, grade: float):
    """Add a new grade entry."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO grades (course_name, credits, grade) VALUES (?, ?, ?)",
            (course_name, credits, grade)
        )
        conn.commit()

def get_all_grades():
    """Retrieve all grades from the database."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, course_name, credits, grade FROM grades ORDER BY id")
        return cursor.fetchall()

def delete_grade(grade_id: int):
    """Delete a grade entry by ID."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM grades WHERE id = ?", (grade_id,))
        conn.commit()

def calculate_gpa(grades):
    """Calculate weighted average GPA."""
    if not grades:
        return 0.0
    total_credits = sum(g['credits'] for g in grades)
    if total_credits == 0:
        return 0.0
    weighted_sum = sum(g['credits'] * g['grade'] for g in grades)
    return weighted_sum / total_credits

# =============================================================================
# STREAMLIT PAGE CONFIG
# =============================================================================

st.set_page_config(
    page_title="UniFlow",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Dark Theme
st.markdown("""
<style>
    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0f0f1a 0%, #1a1a2e 50%, #16213e 100%);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #00d4ff !important;
        text-shadow: 0 0 10px rgba(0, 212, 255, 0.3);
    }
    
    /* Cards/Containers */
    .stContainer, [data-testid="stVerticalBlock"] > div {
        border-radius: 12px;
    }
    
    /* Metrics */
    [data-testid="stMetricValue"] {
        font-size: 3rem !important;
        color: #00ff88 !important;
        text-shadow: 0 0 20px rgba(0, 255, 136, 0.4);
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
    }
    
    /* Task cards */
    .task-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 1rem;
        margin: 0.5rem 0;
        backdrop-filter: blur(10px);
    }
    
    /* Status badges */
    .status-todo {
        background: linear-gradient(90deg, #ff6b6b, #ee5a5a);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
    }
    
    .status-progress {
        background: linear-gradient(90deg, #ffd93d, #f9c74f);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        color: #1a1a2e;
    }
    
    .status-done {
        background: linear-gradient(90deg, #6bcb77, #4ade80);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        color: #1a1a2e;
    }
    
    /* Form inputs */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 8px !important;
        color: white !important;
    }
    
    /* Dividers */
    hr {
        border-color: rgba(0, 212, 255, 0.2);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize database
init_db()

# =============================================================================
# MAIN UI
# =============================================================================

st.markdown("# 📚 UniFlow")
st.markdown("### *Your Student Productivity Dashboard*")
st.markdown("---")

# Two-column layout
left_col, right_col = st.columns([1, 1], gap="large")

# =============================================================================
# LEFT COLUMN: KANBAN BOARD
# =============================================================================

with left_col:
    st.markdown("## 📋 Task Board")
    
    # Add new task form
    with st.form("add_task_form", clear_on_submit=True):
        new_task = st.text_input("➕ New Task", placeholder="Enter task name...")
        add_btn = st.form_submit_button("Add Task", use_container_width=True)
        if add_btn and new_task.strip():
            add_task(new_task.strip())
            st.rerun()
    
    st.markdown("---")
    
    # Get all tasks
    tasks = get_all_tasks()
    
    # Group tasks by status
    todo_tasks = [t for t in tasks if t['status'] == 'To Do']
    progress_tasks = [t for t in tasks if t['status'] == 'In Progress']
    done_tasks = [t for t in tasks if t['status'] == 'Done']
    
    # Kanban columns
    kanban_cols = st.columns(3)
    
    with kanban_cols[0]:
        st.markdown("### 🔴 To Do")
        st.caption(f"{len(todo_tasks)} tasks")
        for task in todo_tasks:
            with st.container():
                st.markdown(f"**{task['task_name']}**")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("▶️", key=f"start_{task['id']}", help="Move to In Progress"):
                        update_task_status(task['id'], 'In Progress')
                        st.rerun()
                with col2:
                    if st.button("🗑️", key=f"del_todo_{task['id']}", help="Delete"):
                        delete_task(task['id'])
                        st.rerun()
                st.markdown("---")
    
    with kanban_cols[1]:
        st.markdown("### 🟡 In Progress")
        st.caption(f"{len(progress_tasks)} tasks")
        for task in progress_tasks:
            with st.container():
                st.markdown(f"**{task['task_name']}**")
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("✅", key=f"done_{task['id']}", help="Move to Done"):
                        update_task_status(task['id'], 'Done')
                        st.rerun()
                with col2:
                    if st.button("🗑️", key=f"del_prog_{task['id']}", help="Delete"):
                        delete_task(task['id'])
                        st.rerun()
                st.markdown("---")
    
    with kanban_cols[2]:
        st.markdown("### 🟢 Done")
        st.caption(f"{len(done_tasks)} tasks")
        for task in done_tasks:
            with st.container():
                st.markdown(f"~~{task['task_name']}~~")
                if st.button("🗑️", key=f"del_done_{task['id']}", help="Delete"):
                    delete_task(task['id'])
                    st.rerun()
                st.markdown("---")

# =============================================================================
# RIGHT COLUMN: GPA CALCULATOR
# =============================================================================

with right_col:
    st.markdown("## 🎓 GPA Calculator")
    
    # Add grade form
    with st.form("add_grade_form", clear_on_submit=True):
        grade_col1, grade_col2, grade_col3 = st.columns(3)
        with grade_col1:
            course_name = st.text_input("Course Name", placeholder="e.g., Calculus I")
        with grade_col2:
            credits = st.number_input("Credits", min_value=1, max_value=10, value=3, step=1)
        with grade_col3:
            grade = st.number_input("Grade (0-100)", min_value=0.0, max_value=100.0, value=85.0, step=0.5)
        
        add_grade_btn = st.form_submit_button("Add Grade", use_container_width=True)
        if add_grade_btn and course_name.strip():
            add_grade(course_name.strip(), int(credits), float(grade))
            st.rerun()
    
    st.markdown("---")
    
    # Get all grades
    grades = get_all_grades()
    
    # GPA Metric
    gpa = calculate_gpa(grades)
    
    metric_cols = st.columns([2, 1])
    with metric_cols[0]:
        st.metric(
            label="📊 Weighted Average (GPA)",
            value=f"{gpa:.2f}",
            delta=None
        )
    with metric_cols[1]:
        total_credits = sum(g['credits'] for g in grades) if grades else 0
        st.metric(label="Total Credits", value=total_credits)
    
    st.markdown("---")
    
    # Grades bar chart using Altair
    if grades:
        st.markdown("### 📈 Grade Distribution")
        
        # Create DataFrame for Altair
        df = pd.DataFrame([dict(g) for g in grades])
        
        # Create bar chart
        chart = alt.Chart(df).mark_bar(
            cornerRadiusTopLeft=8,
            cornerRadiusTopRight=8
        ).encode(
            x=alt.X('course_name:N', title='Course', sort=None, axis=alt.Axis(labelAngle=-45)),
            y=alt.Y('grade:Q', title='Grade', scale=alt.Scale(domain=[0, 100])),
            color=alt.Color('grade:Q', scale=alt.Scale(
                domain=[0, 50, 70, 85, 100],
                range=['#ff6b6b', '#ffd93d', '#4ecdc4', '#6bcb77', '#00ff88']
            ), legend=None),
            tooltip=['course_name', 'credits', 'grade']
        ).properties(
            height=300
        ).configure_axis(
            labelColor='#ffffff',
            titleColor='#00d4ff',
            gridColor='rgba(255,255,255,0.1)'
        ).configure_view(
            strokeWidth=0
        )
        
        st.altair_chart(chart, use_container_width=True)
        
        # Grades table
        st.markdown("### 📝 All Courses")
        for g in grades:
            cols = st.columns([3, 1, 1, 1])
            with cols[0]:
                st.write(f"**{g['course_name']}**")
            with cols[1]:
                st.write(f"{g['credits']} cr")
            with cols[2]:
                st.write(f"{g['grade']:.1f}")
            with cols[3]:
                if st.button("🗑️", key=f"del_grade_{g['id']}"):
                    delete_grade(g['id'])
                    st.rerun()
    else:
        st.info("📭 No grades yet. Add your first course above!")

# =============================================================================
# FOOTER
# =============================================================================

st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: rgba(255,255,255,0.5); font-size: 0.8rem;'>"
    "🚀 UniFlow v1.0 | Built with Streamlit"
    "</div>",
    unsafe_allow_html=True
)
