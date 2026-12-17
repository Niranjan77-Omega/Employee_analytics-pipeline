import streamlit as st
import pandas as pd
import snowflake.connector

# -------------------------------
# 1. PAGE CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="Employee Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Employee Analytics Dashboard")
st.write("Employee data analysis and attrition insights")


# -------------------------------
# 2. CONNECT TO SNOWFLAKE
# -------------------------------

@st.cache_resource
def get_connection():

    config = dict(st.secrets["snowflake"])
    config["warehouse"] = "EMPLOYEE_WH"

    conn = snowflake.connector.connect(**config)

    cursor = conn.cursor()
    cursor.execute("USE WAREHOUSE EMPLOYEE_WH")
    cursor.close()

    return conn


# -------------------------------
# 3. FETCH DATA
# -------------------------------

@st.cache_data(ttl=300)
def load_data():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM EMPLOYEE_DATA_CLEANED
    """)

    rows = cursor.fetchall()
    columns = [col[0] for col in cursor.description]

    df = pd.DataFrame(rows, columns=columns)

    cursor.execute("""
        SELECT *
        FROM EMPLOYEE_KPI_SUMMARY
        ORDER BY UPDATED_ON DESC
        LIMIT 1
    """)

    kpi_rows = cursor.fetchall()
    kpi_columns = [col[0] for col in cursor.description]

    kpi_df = pd.DataFrame(kpi_rows, columns=kpi_columns)

    cursor.close()

    return df, kpi_df


# -------------------------------
# 4. DISPLAY DASHBOARD
# -------------------------------

try:

    df, kpi_df = load_data()

    if df.empty:
        st.warning("No employee records found.")
        st.stop()

    if kpi_df.empty:
        st.warning("No KPI summary found.")
        st.stop()

    # Convert numeric columns safely
    numeric_columns = [
        "AGE",
        "LEAVEORNOT",
        "PAYMENTTIER",
        "EXPERIENCEINCURRENTDOMAIN",
        "JOININGYEAR"
    ]

    for column in numeric_columns:
        if column in df.columns:
            df[column] = pd.to_numeric(
                df[column], errors="coerce"
            )

    kpi = kpi_df.iloc[0]

    # -------------------------------
    # 5. KPI METRICS
    # -------------------------------

    st.header("📌 Key Performance Indicators")

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric(
        "Total Employees",
        int(kpi["TOTAL_EMPLOYEES"])
    )

    col2.metric(
        "Employees Left",
        int(kpi["EMPLOYEES_LEFT"])
    )

    col3.metric(
        "Attrition Rate",
        f'{kpi["ATTRITION_RATE"]:.2f}%'
    )

    col4.metric(
        "Average Age",
        f'{kpi["AVERAGE_AGE"]:.1f}'
    )

    col5.metric(
        "Average Experience",
        f'{kpi["AVERAGE_EXPERIENCE"]:.1f} years'
    )

    st.divider()

    # -------------------------------
    # 6. EMPLOYEE ATTRITION ANALYSIS
    # -------------------------------

    st.header("📉 Employee Attrition Analysis")

    left, right = st.columns(2)

    with left:

        st.subheader("Attrition by City")

        city_attrition = (
            df.groupby("CITY")["LEAVEORNOT"]
            .mean()
            .mul(100)
            .round(2)
            .sort_values(ascending=False)
        )

        st.bar_chart(city_attrition)

    with right:

        st.subheader("Attrition by Education")

        education_attrition = (
            df.groupby("EDUCATION")["LEAVEORNOT"]
            .mean()
            .mul(100)
            .round(2)
            .sort_values(ascending=False)
        )

        st.bar_chart(education_attrition)

    st.divider()

    # -------------------------------
    # 7. PAYMENT TIER ANALYSIS
    # -------------------------------

    st.header("💰 Payment Tier Analysis")

    payment_data = (
        df.groupby("PAYMENTTIER")
        .size()
        .rename("Employee Count")
    )

    st.bar_chart(payment_data)

    st.divider()

    # -------------------------------
    # 8. EMPLOYEE AGE ANALYSIS
    # -------------------------------

    st.header("👥 Employee Age Distribution")

    age_data = (
        df.groupby("AGE")
        .size()
        .rename("Employee Count")
        .sort_index()
    )

    st.line_chart(age_data)

    st.divider()

    # =================================================
    # 9. WHAT WE FOUND ON DATA - PROJECT REPORT
    # =================================================

    st.header("📑 What We Found on Data")

    st.write(
        "This report presents the findings, patterns, "
        "and business insights discovered from the "
        "Employee Analytics dataset."
    )

    report_df = df.copy()

    total = len(report_df)

    left_count = int(
        report_df["LEAVEORNOT"].sum()
    )

    attrition_rate = (
        left_count / total * 100
        if total > 0 else 0
    )

    average_age = report_df["AGE"].mean()

    average_experience = (
        report_df["EXPERIENCEINCURRENTDOMAIN"].mean()
    )

    # -------------------------------
    # 9.1 DATASET OVERVIEW
    # -------------------------------

    st.subheader("1. Dataset Overview")

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Records", total)

    c2.metric(
        "Total Columns",
        len(report_df.columns)
    )

    c3.metric(
        "Employees Left",
        left_count
    )

    st.write(
        f"The dataset contains {total:,} employee records "
        f"and {len(report_df.columns)} attributes. "
        "It includes employee demographics, education, "
        "payment tier, experience, benching history, "
        "and employee attrition information."
    )

    # -------------------------------
    # 9.2 KEY FINDINGS
    # -------------------------------

    st.subheader("2. Key Performance Indicators")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Attrition Rate",
        f"{attrition_rate:.2f}%"
    )

    c2.metric(
        "Average Age",
        f"{average_age:.1f}"
        if pd.notna(average_age) else "N/A"
    )

    c3.metric(
        "Average Experience",
        f"{average_experience:.1f} years"
        if pd.notna(average_experience) else "N/A"
    )

    st.write(
        f"Out of {total:,} employees, {left_count:,} "
        f"employees have left the organization. "
        f"The overall attrition rate is "
        f"{attrition_rate:.2f}%."
    )

    # -------------------------------
    # 9.3 ATTRITION FINDINGS
    # -------------------------------

    st.subheader("3. Employee Attrition Findings")

    def get_attrition_summary(data, column):

        result = (
            data.groupby(column, dropna=False)
            .agg(
                Total_Employees=("LEAVEORNOT", "count"),
                Employees_Left=("LEAVEORNOT", "sum")
            )
        )

        result["Attrition_Rate"] = (
            result["Employees_Left"]
            / result["Total_Employees"] * 100
        ).round(2)

        return result.sort_values(
            "Attrition_Rate",
            ascending=False
        )

    report_findings = []

    for column, label in [
        ("CITY", "City"),
        ("EDUCATION", "Education"),
        ("GENDER", "Gender"),
        ("PAYMENTTIER", "Payment Tier")
    ]:

        st.markdown(f"**Attrition by {label}**")

        summary = get_attrition_summary(
            report_df, column
        )

        st.dataframe(
            summary,
            use_container_width=True
        )

        if not summary.empty:

            highest = summary.iloc[0]
            category = summary.index[0]

            finding = (
                f"{label}: {category} has the highest "
                f"observed attrition rate at "
                f"{highest['Attrition_Rate']:.2f}%."
            )

            report_findings.append(finding)

            st.write(finding)

    # -------------------------------
    # 9.4 BENCH ANALYSIS
    # -------------------------------

    st.subheader("4. Employee Benching Findings")

    bench_summary = get_attrition_summary(
        report_df,
        "EVERBENCHED"
    )

    st.dataframe(
        bench_summary,
        use_container_width=True
    )

    if len(bench_summary) > 0:

        highest_bench = bench_summary.iloc[0]

        st.write(
            f"The highest observed attrition rate "
            f"among the benching categories is "
            f"{highest_bench['Attrition_Rate']:.2f}% "
            f"for {bench_summary.index[0]}."
        )

    st.write(
        "This analysis compares employees who have "
        "previously been benched with those who have "
        "never been benched."
    )

    # -------------------------------
    # 9.5 BUSINESS INSIGHTS
    # -------------------------------

    st.subheader("5. Business Insights")

    for finding in report_findings:
        st.write("• " + finding)

    st.write(
        "These findings help HR teams identify employee "
        "groups that may require further investigation."
    )

    # -------------------------------
    # 9.6 BUSINESS RECOMMENDATIONS
    # -------------------------------

    st.subheader("6. Business Recommendations")

    st.markdown("""
    **1. Employee Retention**

    Investigate why employees are leaving and develop
    appropriate retention strategies.

    **2. Career Development**

    Provide employees with training, mentoring,
    and career-growth opportunities.

    **3. Bench Management**

    Monitor benched employees and improve project
    allocation and engagement.

    **4. Compensation Analysis**

    Review compensation and payment-tier differences
    to identify possible employee concerns.

    **5. Targeted HR Strategies**

    Investigate employee groups with higher observed
    attrition rates and develop suitable engagement
    initiatives.
    """)

    st.info(
        "Note: Higher attrition in a group indicates an "
        "observed association, not proof that the group "
        "characteristic caused employees to leave."
    )

    # -------------------------------
    # 9.7 DOWNLOAD REPORT
    # -------------------------------

    st.subheader("7. Download Project Report")

    report_text = f"""
EMPLOYEE ANALYTICS
WHAT WE FOUND ON DATA

DATASET OVERVIEW
Total Records: {total}
Total Columns: {len(report_df.columns)}

KEY PERFORMANCE INDICATORS
Employees Left: {left_count}
Attrition Rate: {attrition_rate:.2f}%
Average Age: {average_age:.1f}
Average Experience: {average_experience:.1f}

ATTRITION FINDINGS
{chr(10).join(report_findings)}

BENCH ANALYSIS
{bench_summary.to_string()}

BUSINESS RECOMMENDATIONS
1. Improve employee retention.
2. Provide career development opportunities.
3. Monitor employee benching.
4. Review compensation.
5. Improve employee engagement.

Note: These are observational findings, not proof
of causal relationships.
"""

    st.download_button(
        label="📥 Download Data Findings Report",
        data=report_text,
        file_name="Employee_Analytics_Report.txt",
        mime="text/plain"
    )

    st.divider()

    # -------------------------------
    # 10. DISPLAY EMPLOYEE DATA
    # -------------------------------

    st.header("📋 Employee Data Preview")

    st.dataframe(
        df.head(20),
        use_container_width=True
    )

    st.caption(
        f"Total records loaded: {len(df)}"
    )

except Exception as e:

    st.error(f"Something went wrong: {e}")

    st.info(
        "Check your Snowflake credentials, "
        "table names and connection."
    )


# -------------------------------
# 11. REFRESH BUTTON
# -------------------------------

if st.button("🔄 Refresh Dashboard"):

    st.cache_data.clear()
    st.rerun()