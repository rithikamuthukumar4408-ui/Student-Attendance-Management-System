import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
from datetime import date

# ------------------ Database Setup ------------------
conn = sqlite3.connect("attendance.db")
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS attendance
             (StudentID TEXT, Name TEXT, Subject TEXT, Date TEXT, Status TEXT)''')
conn.commit()

# ------------------ Load Student Details ------------------
@st.cache_data
def load_students():
    try:
        students = pd.read_csv("students.csv")
        return students
    except:
        return pd.DataFrame(columns=["StudentID", "Name", "Subject"])

students = load_students()

# ------------------ Streamlit UI ------------------
st.title("🎓 Student Attendance Management System")

menu = ["Mark Attendance", "View Records", "Summary Report", "Upload Students"]
choice = st.sidebar.radio("📌 Menu", menu)

# ------------------ Upload Students ------------------
if choice == "Upload Students":
    st.subheader("📤 Upload Student Details (CSV)")
    uploaded_file = st.file_uploader("Upload CSV file", type=["csv"])
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        df.to_csv("students.csv", index=False)
        st.success("✅ Student details uploaded successfully! Refresh page to see changes.")
        st.dataframe(df)

# ------------------ Mark Attendance ------------------
elif choice == "Mark Attendance":
    st.subheader("✅ Mark Attendance")

    if students.empty:
        st.warning("⚠️ No students found. Please upload a student list first.")
    else:
        student = st.selectbox("Select Student", students["Name"])
        sid = students[students["Name"] == student]["StudentID"].values[0]
        subject = students[students["Name"] == student]["Subject"].values[0]
        status = st.radio("Status", ["Present", "Absent"])
        if st.button("Submit"):
            today = str(date.today())
            c.execute("INSERT INTO attendance VALUES (?,?,?,?,?)", (sid, student, subject, today, status))
            conn.commit()
            st.success(f"Attendance marked for {student} ({status})")

# ------------------ View Records ------------------
elif choice == "View Records":
    st.subheader("📜 Attendance Records")
    df = pd.read_sql("SELECT * FROM attendance", conn)
    st.dataframe(df)

# ------------------ Summary Report ------------------
elif choice == "Summary Report":
    st.subheader("📊 Attendance Summary Report")
    df = pd.read_sql("SELECT * FROM attendance", conn)
    if not df.empty:
        summary = df.groupby(["StudentID", "Name", "Subject"])["Status"].apply(
            lambda x: (x == "Present").sum() / len(x) * 100
        ).reset_index(name="Attendance %")
        st.dataframe(summary)

        low_attendance = summary[summary["Attendance %"] < 75]
        st.warning("⚠️ Students below 75% attendance")
        st.dataframe(low_attendance)
    else:
        st.info("No attendance data available.")
