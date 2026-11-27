# Student Performance and Attendance Dashboard

A Python-based dashboard built with Streamlit to analyze student academic performance and attendance.

## Overview
The project combines student marks and attendance data to generate academic insights, identify low-performing students, and monitor attendance.

## Key Features
- **Overview:** Student count, pass rate, average percentage, and topper.
- **Performance Analysis:** Subject averages, grades, and student rankings.
- **Attendance Analysis:** Attendance percentages and low-attendance records.
- **Student Records:** Search, filter, and view individual student details.

## Technologies
- Python
- Pandas and NumPy
- Streamlit
- Plotly
- CSV datasets

## Project Structure
```text
Student-Performance-Dashboard/
├── data/
│   ├── students_marks.csv
│   ├── students_attendance.csv
│   └── students_cleaned.csv
├── src/
│   └── data_processing.py
├── app.py
├── requirements.txt
└── README.md
```

## Execution

**1. Install dependencies**
```bash
python -m pip install -r requirements.txt
```

**2. Process datasets**
```bash
python src/data_processing.py
```

**3. Run dashboard**
```bash
python -m streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## Data Processing
- Merges marks and attendance using Student ID.
- Handles missing and absent marks.
- Calculates total marks, percentages, grades, and ranks.
- Classifies results as Pass, Fail, or Pending.
- Identifies attendance below 75%.

## Objective
To simplify student performance monitoring through data processing, analysis, and interactive visualizations.

**Project Type:** Academic Project  
**Domain:** Data Analysis and Visualization