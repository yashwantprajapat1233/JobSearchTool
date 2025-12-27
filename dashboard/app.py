import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
import sys
import os

# =========================
# IMPORT PATH
# =========================
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from db_config import DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME


# =========================
# DATABASE CONNECTION
# =========================
engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Job Market Research Tool",
    page_icon="💼",
    layout="wide"
)

# =========================
# HEADER
# =========================
st.title("💼 Job Market Research Dashboard")
st.markdown(
    "Analyze job trends, skill demand, and hiring companies using real job market data."
)

# =========================
# DATA LOADING (CACHED)
# =========================
@st.cache_data
def load_jobs():
    query = """
    SELECT job_id, company, job_title, location,
           posted_date, apply_url
    FROM jobs
    ORDER BY posted_date DESC;
    """
    df = pd.read_sql(query, engine)
    df["posted_date"] = pd.to_datetime(df["posted_date"])
    return df


@st.cache_data
def load_skills():
    query = """
    SELECT js.job_id, s.skill_name
    FROM job_skills js
    JOIN skills s ON js.skill_id = s.skill_id;
    """
    return pd.read_sql(query, engine)


jobs_df = load_jobs()
skills_df = load_skills()

# =========================
# SIDEBAR FILTERS
# =========================
st.sidebar.header("🔍 Filter Jobs")

# Skill filter
all_skills = sorted(skills_df["skill_name"].unique())
selected_skills = st.sidebar.multiselect("Skills", all_skills)

# Location filter
all_locations = sorted(jobs_df["location"].dropna().unique())
selected_location = st.sidebar.selectbox("Location", ["All"] + all_locations)

# Company search
company_search = st.sidebar.text_input("Company name")

# Job title search
job_title_search = st.sidebar.text_input("Job title contains")

# =========================
# APPLY FILTERS
# =========================
filtered_jobs = jobs_df.copy()

if selected_skills:
    job_ids = skills_df[
        skills_df["skill_name"].isin(selected_skills)
    ]["job_id"].unique()
    filtered_jobs = filtered_jobs[filtered_jobs["job_id"].isin(job_ids)]

if selected_location != "All":
    filtered_jobs = filtered_jobs[
        filtered_jobs["location"] == selected_location
    ]

if company_search:
    filtered_jobs = filtered_jobs[
        filtered_jobs["company"]
        .str.contains(company_search, case=False, na=False)
    ]

if job_title_search:
    filtered_jobs = filtered_jobs[
        filtered_jobs["job_title"]
        .str.contains(job_title_search, case=False, na=False)
    ]

# =========================
# KPI METRICS
# =========================
c1, c2, c3 = st.columns(3)

c1.metric("Total Jobs", len(jobs_df))
c2.metric("Filtered Jobs", len(filtered_jobs))
c3.metric("Companies", filtered_jobs["company"].nunique())

# =========================
# TOP SKILLS
# =========================
st.subheader("🔥 Top In-Demand Skills")

top_skills = (
    skills_df["skill_name"]
    .value_counts()
    .head(15)
    .reset_index()
)

top_skills.columns = ["Skill", "Demand"]
st.bar_chart(top_skills, x="Skill", y="Demand")

# =========================
# TOP COMPANIES
# =========================
st.subheader("🏢 Companies Hiring the Most")

top_companies = (
    filtered_jobs["company"]
    .value_counts()
    .head(10)
    .reset_index()
)

top_companies.columns = ["Company", "Jobs Posted"]
st.dataframe(top_companies, use_container_width=True)

# =========================
# JOB POSTING TREND
# =========================
st.subheader("📈 Job Posting Trend")

trend = (
    jobs_df
    .groupby(jobs_df["posted_date"].dt.to_period("M"))
    .size()
    .reset_index(name="jobs")
)

trend["posted_date"] = trend["posted_date"].astype(str)
st.line_chart(trend, x="posted_date", y="jobs")

# =========================
# JOB LISTINGS TABLE
# =========================
st.subheader("📋 Job Listings")

display_df = filtered_jobs[
    ["company", "job_title", "location", "posted_date"]
].copy()

display_df["posted_date"] = display_df["posted_date"].dt.date
st.dataframe(display_df, use_container_width=True)

# =========================
# JOB DETAILS VIEW (FIXED)
# =========================
st.subheader("🔎 Job Details")

# Use job_id for safe selection
job_options = filtered_jobs[["job_id", "job_title", "company"]].drop_duplicates()

job_label_map = {
    row["job_id"]: f"{row['job_title']} | {row['company']}"
    for _, row in job_options.iterrows()
}

selected_job_id = st.selectbox(
    "Select a job",
    options=list(job_label_map.keys()),
    format_func=lambda x: job_label_map[x]
)

job = filtered_jobs[filtered_jobs["job_id"] == selected_job_id].iloc[0]

st.markdown(f"### {job['job_title']}")
st.markdown(f"**Company:** {job['company']}")
st.markdown(f"**Location:** {job['location']}")
st.markdown(f"**Posted Date:** {job['posted_date'].date()}")

if "apply_url" in job and pd.notna(job["apply_url"]):
    st.markdown(f"[👉 Apply Here]({job['apply_url']})", unsafe_allow_html=True)
else:
    st.info("Apply link not available")
