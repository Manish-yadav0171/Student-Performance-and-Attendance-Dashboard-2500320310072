
import pandas as pd
from pathlib import Path

# Get project directory
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

# Load datasets
marks_df = pd.read_csv(DATA_DIR / "students_marks.csv")
attendance_df = pd.read_csv(DATA_DIR / "students_attendance.csv")

print("========== DATASETS LOADED ==========")

print("Marks Dataset Shape:", marks_df.shape)
print("Attendance Dataset Shape:", attendance_df.shape)

print("\nMARKS DATASET")
print(marks_df.head())

print("\nATTENDANCE DATASET")
print(attendance_df.head())

# ==========================================
# STAGE 3.3 - DATA QUALITY CHECKS
# ==========================================

print("\n========== DATA QUALITY CHECKS ==========")

# 1. Check data types
print("\nMARKS DATA TYPES:")
print(marks_df.dtypes)

print("\nATTENDANCE DATA TYPES:")
print(attendance_df.dtypes)

# 2. Check missing values
print("\nMISSING VALUES IN MARKS:")
print(marks_df.isnull().sum())

print("\nMISSING VALUES IN ATTENDANCE:")
print(attendance_df.isnull().sum())

# 3. Check duplicate rows
print("\nDUPLICATE ROWS:")
print("Marks:", marks_df.duplicated().sum())
print("Attendance:", attendance_df.duplicated().sum())

# 4. Check duplicate Student IDs
print("\nDUPLICATE STUDENT IDs:")
print("Marks:", marks_df["Student_ID"].duplicated().sum())
print("Attendance:", attendance_df["Student_ID"].duplicated().sum())

# 5. Check total records
print("\nTOTAL RECORDS:")
print("Marks:", len(marks_df))
print("Attendance:", len(attendance_df))


# ==========================================
# STAGE 3.4 - MERGE DATASETS
# ==========================================

print("\n========== MERGING DATASETS ==========")

# Merge marks and attendance using Student_ID
merged_df = pd.merge(
    marks_df,
    attendance_df,
    on="Student_ID",
    how="inner",
    suffixes=("_marks", "_attendance"),
    validate="one_to_one"
)

# Display merged dataset information
print("\nMERGE SUCCESSFUL")

print("Merged Dataset Shape:", merged_df.shape)
print("Total Students:", len(merged_df))

print("\nMERGED DATASET:")
print(merged_df.head())

# Verify student names
name_match = (
    merged_df["Name_marks"] == merged_df["Name_attendance"]
)

print("\nNAME MATCHING CHECK:")
print("Matching Names:", name_match.sum())
print("Name Mismatches:", (~name_match).sum())

# Verify student IDs
print("\nSTUDENT ID CHECK:")
print("Unique Student IDs:", merged_df["Student_ID"].nunique())


# ==========================================
# STAGE 3.5 - ATTENDANCE CALCULATION
# ==========================================

print("\n========== ATTENDANCE ANALYSIS ==========")

# Calculate attendance percentage
merged_df["Attendance_Percentage"] = (
    merged_df["Classes_Attended"] /
    merged_df["Total_Classes"]
) * 100

# Identify low attendance students
# Below 75% = Low Attendance
merged_df["Attendance_Status"] = merged_df[
    "Attendance_Percentage"
].apply(
    lambda x: "Low Attendance" if x < 75 else "Good Attendance"
)

# Display attendance details
print("\nSTUDENT ATTENDANCE:")
print(
    merged_df[
        [
            "Student_ID",
            "Name_marks",
            "Classes_Attended",
            "Total_Classes",
            "Attendance_Percentage",
            "Attendance_Status"
        ]
    ].to_string(index=False)
)

# Attendance summary
low_attendance = (
    merged_df["Attendance_Percentage"] < 75
).sum()

good_attendance = (
    merged_df["Attendance_Percentage"] >= 75
).sum()

print("\nATTENDANCE SUMMARY:")
print("Total Students:", len(merged_df))
print("Low Attendance:", low_attendance)
print("Good Attendance:", good_attendance)


# ==========================================
# STAGE 3.6 - HANDLE MISSING AND ABSENT MARKS
# ==========================================

print("\n========== MISSING AND ABSENT MARKS ==========")

# Subjects included in the analysis
subjects = [
    "Maths",
    "Physics",
    "Chemistry",
    "English",
    "Computer"
]

# Identify absent and missing marks
absent_mask = merged_df[subjects].eq("AB")
missing_mask = merged_df[subjects].isnull()

# Count absent and missing marks
print("Total Absent Marks:", absent_mask.sum().sum())
print("Total Missing Marks:", missing_mask.sum().sum())

# Create a separate numeric marks dataset
numeric_marks = merged_df[subjects].apply(
    pd.to_numeric,
    errors="coerce"
)

# Replace AB with 0 for calculation
numeric_marks = numeric_marks.mask(absent_mask, 0)

# Preserve the original dataset and add calculation columns
for subject in subjects:
    merged_df[subject + "_Numeric"] = numeric_marks[subject]

# Add student-level status
merged_df["Absent_Subjects"] = absent_mask.sum(axis=1)
merged_df["Missing_Subjects"] = missing_mask.sum(axis=1)

print("\nSTUDENTS WITH ABSENT OR MISSING MARKS:")

print(
    merged_df.loc[
        (merged_df["Absent_Subjects"] > 0) |
        (merged_df["Missing_Subjects"] > 0),
        [
            "Student_ID",
            "Name_marks",
            "Absent_Subjects",
            "Missing_Subjects"
        ]
    ].to_string(index=False)
)

# ==========================================
# STAGE 3.7 - TOTAL MARKS AND PERCENTAGE
# ==========================================

print("\n========== MARKS CALCULATION ==========")

# Calculate total marks
# Missing marks remain NaN, while AB is treated as 0
merged_df["Total_Marks"] = numeric_marks.sum(
    axis=1,
    min_count=len(subjects)
)

# Calculate percentage
merged_df["Percentage"] = (
    merged_df["Total_Marks"] / 500
) * 100

# Display student performance
print("\nSTUDENT PERFORMANCE:")

print(
    merged_df[
        [
            "Student_ID",
            "Name_marks",
            "Total_Marks",
            "Percentage"
        ]
    ].to_string(index=False)
)

# Class performance summary
print("\nCLASS PERFORMANCE SUMMARY:")

print("Average Total Marks:", merged_df["Total_Marks"].mean())
print("Average Percentage:", merged_df["Percentage"].mean())
print("Highest Marks:", merged_df["Total_Marks"].max())
print("Lowest Marks:", merged_df["Total_Marks"].min())


# ==========================================
# GRADE CALCULATION
# ==========================================

def calculate_grade(percentage):

    if pd.isna(percentage):
        return "Pending"

    elif percentage >= 90:
        return "A+"

    elif percentage >= 80:
        return "A"

    elif percentage >= 70:
        return "B"

    elif percentage >= 60:
        return "C"

    elif percentage >= 50:
        return "D"

    elif percentage >= 40:
        return "E"

    else:
        return "F"


merged_df["Grade"] = merged_df["Percentage"].apply(
    calculate_grade
)


# ==========================================
# STAGE 3.8 - PASS / FAIL / PENDING
# ==========================================

print("\n========== STUDENT RESULT ANALYSIS ==========")

# Passing marks in each subject
PASS_MARKS = 40

# Count passed and failed subjects
merged_df["Subjects_Passed"] = (
    numeric_marks >= PASS_MARKS
).sum(axis=1)

merged_df["Subjects_Failed"] = (
    numeric_marks < PASS_MARKS
).sum(axis=1)

# Default result
merged_df["Result"] = "Pending"

# Identify students with missing marks
pending_mask = missing_mask.any(axis=1)

# Identify failed students
fail_mask = (
    (numeric_marks < PASS_MARKS).any(axis=1)
    & ~pending_mask
)

# Identify passed students
pass_mask = (
    (numeric_marks >= PASS_MARKS).all(axis=1)
    & ~pending_mask
)

# Assign results
merged_df.loc[fail_mask, "Result"] = "Fail"
merged_df.loc[pass_mask, "Result"] = "Pass"

# Display results
print("\nSTUDENT RESULTS:")

print(
    merged_df[
        [
            "Student_ID",
            "Name_marks",
            "Total_Marks",
            "Subjects_Passed",
            "Subjects_Failed",
            "Result"
        ]
    ].to_string(index=False)
)

# Result summary
passed = (merged_df["Result"] == "Pass").sum()
failed = (merged_df["Result"] == "Fail").sum()
pending = (merged_df["Result"] == "Pending").sum()

eligible = passed + failed

pass_rate = (
    passed / eligible * 100
    if eligible > 0 else 0
)

print("\nCLASS RESULT SUMMARY:")
print("Passed Students:", passed)
print("Failed Students:", failed)
print("Pending Results:", pending)
print("Pass Rate:", round(pass_rate, 2), "%")


# ==========================================
# STAGE 3.9 - RANKING AND TOPPER
# ==========================================

print("\n========== STUDENT RANKING ==========")

# Rank students by total marks
# Students with equal marks receive equal ranks
merged_df["Rank"] = merged_df["Total_Marks"].rank(
    method="min",
    ascending=False
)

# Display ranking
ranking_df = merged_df.dropna(
    subset=["Total_Marks"]
).sort_values(
    by=["Rank", "Name_marks"]
)

print("\nSTUDENT RANKING TABLE:")

print(
    ranking_df[
        [
            "Student_ID",
            "Name_marks",
            "Total_Marks",
            "Percentage",
            "Rank",
            "Result"
        ]
    ].to_string(index=False)
)

# Identify topper
topper_df = merged_df[
    merged_df["Rank"] == 1
]

print("\nTOPPER DETAILS:")

print(
    topper_df[
        [
            "Student_ID",
            "Name_marks",
            "Total_Marks",
            "Percentage",
            "Rank"
        ]
    ].to_string(index=False)
)

print("\nTotal Toppers:", len(topper_df))


# ==========================================
# STAGE 3.10 - FINAL PROCESSED DATASET
# ==========================================

print("\n========== FINAL DATASET PREPARATION ==========")

# Create final dataset
final_df = merged_df.copy()

# Remove duplicate name and temporary numeric columns
final_df = final_df.drop(
    columns=["Name_attendance"] +
    [subject + "_Numeric" for subject in subjects]
)

# Rename student name column
final_df = final_df.rename(
    columns={"Name_marks": "Name"}
)

# Display final dataset
print("\nFINAL DATASET:")
print(final_df.head())

print("\nFINAL DATASET SHAPE:", final_df.shape)
print("TOTAL STUDENTS:", len(final_df))

# Display final column names
print("\nFINAL COLUMNS:")
print(final_df.columns.tolist())


# ==========================================
# STAGE 3.11 - EXPORT FINAL DATASET
# ==========================================

OUTPUT_FILE = DATA_DIR / "students_cleaned.csv"

final_df.to_csv(OUTPUT_FILE, index=False)

print("\n========== EXPORT SUCCESSFUL ==========")
print("File saved at:", OUTPUT_FILE)

# Verify exported CSV
exported_df = pd.read_csv(OUTPUT_FILE)

print("\nEXPORTED DATASET VERIFICATION:")
print("Dataset Shape:", exported_df.shape)
print("Total Records:", len(exported_df))

print("\nEXPORTED FILE PREVIEW:")
print(
    exported_df[
        ["Student_ID", "Name", "Total_Marks", "Percentage", "Result", "Rank"]
    ].head(10).to_string(index=False)
)
