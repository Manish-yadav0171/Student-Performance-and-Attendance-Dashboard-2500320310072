import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)

# ==========================================
# 2. LOAD PROCESSED DATASET
# ==========================================
BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "students_cleaned.csv"

@st.cache_data
def load_data():
    return pd.read_csv(DATA_FILE)

try:
    df = load_data()
except FileNotFoundError:
    st.error("students_cleaned.csv not found. Run data_processing.py first.")
    st.stop()

# Check that the essential columns exist
required_columns = [
    "Student_ID", "Name", "Total_Marks", "Percentage", "Rank",
    "Result", "Attendance_Percentage", "Attendance_Status",
    "Classes_Attended", "Total_Classes"
]
missing_columns = [column for column in required_columns if column not in df.columns]

if missing_columns:
    st.error(f"Your cleaned dataset is missing these columns: {', '.join(missing_columns)}")
    st.info("Run: python src/data_processing.py")
    st.stop()

SUBJECTS = ["Maths", "Physics", "Chemistry", "English", "Computer"]
missing_subjects = [subject for subject in SUBJECTS if subject not in df.columns]

if missing_subjects:
    st.error(f"Subject columns missing from dataset: {', '.join(missing_subjects)}")
    st.stop()

# ==========================================
# 3. COMMON CALCULATIONS
# ==========================================
total_students = len(df)

passed = int((df["Result"] == "Pass").sum())
failed = int((df["Result"] == "Fail").sum())
pending = int((df["Result"] == "Pending").sum())

eligible = passed + failed
pass_rate = (passed / eligible * 100) if eligible else 0

average_percentage = df["Percentage"].mean()
low_attendance = int((df["Attendance_Percentage"] < 75).sum())
good_attendance = int((df["Attendance_Percentage"] >= 75).sum())

rank_values = pd.to_numeric(df["Rank"], errors="coerce")
topper_df = df[rank_values == rank_values.min()] if rank_values.notna().any() else df.iloc[0:0]

# ==========================================
# 4. SIDEBAR NAVIGATION
# ==========================================
st.sidebar.title("🎓 Student Analytics")
st.sidebar.caption("Performance & Attendance Dashboard")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Performance Analysis",
        "Attendance Analysis",
        "Student Records"
    ]
)

st.sidebar.divider()
st.sidebar.info(f"Academic Dashboard | {total_students} Students")

# ==========================================
# 5. OVERVIEW PAGE
# ==========================================
if page == "Overview":

    st.title("🎓 Student Performance Dashboard")
    st.write("Welcome to the Student Performance and Attendance Analytics System.")
    st.divider()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Students", total_students)
    col2.metric("Pass Rate", f"{pass_rate:.2f}%")
    col3.metric(
        "Average Percentage",
        f"{average_percentage:.2f}%" if pd.notna(average_percentage) else "N/A"
    )
    col4.metric("Low Attendance", low_attendance)

    st.subheader("Class Result Summary")
    c1, c2, c3 = st.columns(3)
    c1.metric("Passed Students", passed)
    c2.metric("Failed Students", failed)
    c3.metric("Pending Results", pending)

    st.divider()
    st.subheader("🏆 Class Topper")

    if not topper_df.empty:
        for _, student in topper_df.iterrows():
            total = student["Total_Marks"]
            percentage = student["Percentage"]
            st.success(
                f"{student['Name']} | "
                f"{total:.0f}/500 | "
                f"{percentage:.2f}%"
            )
    else:
        st.info("Topper information is not available.")

    st.subheader("Result Distribution")
    result_data = pd.DataFrame({
        "Result": ["Pass", "Fail", "Pending"],
        "Students": [passed, failed, pending]
    })

    fig = px.pie(
        result_data,
        names="Result",
        values="Students",
        hole=0.45,
        title="Student Result Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# 6. PERFORMANCE ANALYSIS PAGE
# ==========================================
elif page == "Performance Analysis":

    st.title("📊 Performance Analysis")

    # Convert marks to numeric for calculations.
    # AB is counted as zero; genuinely missing marks remain NaN.
    subject_data = df[SUBJECTS].copy()

    for subject in SUBJECTS:
        original_values = subject_data[subject].astype(str).str.strip()
        subject_data[subject] = pd.to_numeric(
            subject_data[subject].replace("AB", 0),
            errors="coerce"
        )
        subject_data.loc[original_values == "AB", subject] = 0

    subject_average = (
        subject_data.mean()
        .rename_axis("Subject")
        .reset_index(name="Average Marks")
    )

    st.subheader("Subject-wise Average Marks")
    fig = px.bar(
        subject_average,
        x="Subject",
        y="Average Marks",
        text="Average Marks",
        title="Average Marks in Each Subject",
        color="Subject"
    )
    fig.update_traces(texttemplate="%{text:.2f}", textposition="outside")
    st.plotly_chart(fig, use_container_width=True)

    # Grade distribution, shown only if Grade exists in the cleaned file.
    if "Grade" in df.columns:
        st.divider()
        st.subheader("Grade Distribution")
        grade_df = (
            df[df["Grade"].notna() & (df["Grade"] != "Pending")]
            .groupby("Grade")
            .size()
            .reset_index(name="Students")
        )

        grade_order = ["A+", "A", "B", "C", "D", "E", "F"]
        grade_df["Grade"] = pd.Categorical(
            grade_df["Grade"],
            categories=grade_order,
            ordered=True
        )
        grade_df = grade_df.sort_values("Grade")

        if not grade_df.empty:
            fig = px.bar(
                grade_df,
                x="Grade",
                y="Students",
                text="Students",
                title="Student Grade Distribution",
                color="Grade"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No grade data is available.")

    st.divider()
    st.subheader("Top 10 Students")

    top_students = (
        df.dropna(subset=["Total_Marks"])
        .sort_values("Rank")
        .head(10)
    )

    fig = px.bar(
        top_students,
        x="Name",
        y="Total_Marks",
        color="Total_Marks",
        title="Top 10 Students by Total Marks",
        text="Total_Marks"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Student Ranking")
    ranking_columns = [
        "Student_ID", "Name", "Total_Marks",
        "Percentage", "Rank", "Result"
    ]
    ranking = df.dropna(subset=["Rank"]).sort_values("Rank")

    st.dataframe(
        ranking[ranking_columns],
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# 7. ATTENDANCE ANALYSIS PAGE
# ==========================================
elif page == "Attendance Analysis":

    st.title("📅 Attendance Analysis")

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Students", total_students)
    col2.metric("Low Attendance", low_attendance)
    col3.metric("Good Attendance", good_attendance)

    st.divider()
    st.subheader("Attendance Distribution")

    attendance_data = pd.DataFrame({
        "Attendance Status": ["Low Attendance", "Good Attendance"],
        "Students": [low_attendance, good_attendance]
    })

    fig = px.pie(
        attendance_data,
        names="Attendance Status",
        values="Students",
        hole=0.4,
        title="Attendance Status Distribution"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Student-wise Attendance")
    attendance_chart_df = df.sort_values("Attendance_Percentage")

    fig = px.bar(
        attendance_chart_df,
        x="Name",
        y="Attendance_Percentage",
        color="Attendance_Status",
        title="Attendance Percentage by Student"
    )
    fig.add_hline(
        y=75,
        line_dash="dash",
        annotation_text="75% Attendance Threshold"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Students Below 75% Attendance")
    low_df = df[df["Attendance_Percentage"] < 75]

    st.dataframe(
        low_df[
            [
                "Student_ID",
                "Name",
                "Classes_Attended",
                "Total_Classes",
                "Attendance_Percentage"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

# ==========================================
# 8. STUDENT RECORDS PAGE
# ==========================================
elif page == "Student Records":

    st.title("👨‍🎓 Student Records")

    search = st.text_input("Search by Student Name or Student ID")
    filtered_df = df.copy()

    if search:
        name_match = filtered_df["Name"].astype(str).str.contains(
            search, case=False, na=False
        )
        id_match = filtered_df["Student_ID"].astype(str).str.contains(
            search, na=False
        )
        filtered_df = filtered_df[name_match | id_match]

    result_filter = st.selectbox(
        "Filter by Result",
        ["All", "Pass", "Fail", "Pending"]
    )

    if result_filter != "All":
        filtered_df = filtered_df[filtered_df["Result"] == result_filter]

    st.divider()
    st.subheader("Student Profile")

    if not filtered_df.empty:

        selected_name = st.selectbox(
            "Select a Student",
            filtered_df["Name"].astype(str).tolist()
        )

        student = filtered_df[
            filtered_df["Name"].astype(str) == selected_name
        ].iloc[0]

        st.markdown(f"### {student['Name']}")
        st.caption(f"Student ID: {student['Student_ID']}")

        col1, col2, col3, col4 = st.columns(4)

        total = student["Total_Marks"]
        percentage = student["Percentage"]
        rank = student["Rank"]
        attendance = student["Attendance_Percentage"]

        col1.metric(
            "Total Marks",
            f"{total:.0f}/500" if pd.notna(total) else "Pending"
        )
        col2.metric(
            "Percentage",
            f"{percentage:.2f}%" if pd.notna(percentage) else "Pending"
        )
        col3.metric(
            "Attendance",
            f"{attendance:.2f}%" if pd.notna(attendance) else "N/A"
        )
        col4.metric(
            "Rank",
            int(rank) if pd.notna(rank) else "N/A"
        )

        st.write("**Academic Result:**", student["Result"])

        if "Grade" in df.columns:
            st.write("**Grade:**", student["Grade"])

        st.subheader("Subject-wise Marks")
        profile_marks = pd.DataFrame({
            "Subject": SUBJECTS,
            "Marks": [student[subject] for subject in SUBJECTS]
        })

        st.dataframe(
            profile_marks,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("No student records found for the selected search/filter.")

    st.divider()
    st.subheader("Complete Student Records")
    st.write(f"Records Found: {len(filtered_df)}")

    st.dataframe(
        filtered_df,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 9. FOOTER
# ==========================================
st.divider()
st.caption(
    "Student Performance and Attendance Dashboard | "
    "Developed using Python, Pandas, Streamlit and Plotly"
)
