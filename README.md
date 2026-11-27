# Student Performance and Attendance Dashboard

[![Live Demo](https://img.shields.io/badge/Live-Dashboard-FF4B4B?logo=streamlit)](https://student-performance-and-attendance-dashboard.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Built%20With-Streamlit-red?logo=streamlit)](https://streamlit.io/)

**🚀 Live Dashboard:** [Open Project](https://student-performance-and-attendance-dashboard.streamlit.app/)

## Overview
A Python-based interactive dashboard for analyzing student academic performance and attendance using data processing and visualization.

## Key Features
- **Overview:** Student statistics, pass rate, average percentage, and topper.
- **Performance Analysis:** Subject averages, grades, and student rankings.
- **Attendance Analysis:** Attendance percentages and low-attendance records.
- **Student Records:** Search, filter, and individual student details.

## Technologies
Python | Pandas | NumPy | Streamlit | Plotly | CSV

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

**Install dependencies**
```bash
pip install -r requirements.txt
```

**Process datasets**
```bash
python src/data_processing.py
```

**Run dashboard**
```bash
streamlit run app.py
```

## Data Processing
- Merges marks and attendance using Student ID.
- Handles missing and absent marks.
- Calculates marks, percentages, grades, and rankings.
- Classifies results as Pass, Fail, or Pending.
- Identifies attendance below 75%.

## Objective
To simplify student performance monitoring through data analysis and interactive visualizations.

**Project Type:** Academic Project  
**Domain:** Data Analysis and Visualization
