import pandas as pd
from typing import List, Dict
from bs4 import BeautifulSoup  # pip install beautifulsoup4


def clean_html(raw_html: str) -> str:
    """
    Remove HTML tags from a string.
    """
    if not raw_html:
        return ""
    return BeautifulSoup(raw_html, "html.parser").get_text(
        separator=" ", strip=True
    )


def transform_jobs(raw_jobs: List[Dict]) -> pd.DataFrame:
    """
    Transform raw job data into a clean, structured DataFrame.

    Steps:
    1. Filter valid job records
    2. Clean HTML descriptions
    3. Rename and standardize columns
    4. Normalize skills
    5. Handle missing values
    6. Remove duplicates

    Args:
        raw_jobs (List[Dict]): Raw job data from API

    Returns:
        pd.DataFrame: Cleaned job dataset
    """

    if not raw_jobs:
        return pd.DataFrame()

    # 1. Filter valid job records (skip metadata)
    valid_jobs = [job for job in raw_jobs if isinstance(job, dict) and "id" in job]
    df = pd.DataFrame(valid_jobs)

    if df.empty:
        return df

    # 2. Clean HTML from description
    if "description" in df.columns:
        df["description"] = df["description"].apply(clean_html)
    else:
        df["description"] = ""

    # 3. Rename columns
    df = df.rename(columns={
        "id": "job_id",
        "position": "job_title",
        "tags": "skills",
        "date": "posted_date"
    })

    # 4. Normalize skills list
    df["skills"] = df.get("skills", []).apply(
        lambda x: [skill.lower().strip() for skill in x]
        if isinstance(x, list) else []
    )

    # 5. Handle missing values safely
    df["location"] = df.get("location", "Remote").fillna("Remote")
    df["company"] = df.get("company", "Unknown").fillna("Unknown")

    # Convert date safely
    df["posted_date"] = pd.to_datetime(
        df.get("posted_date"),
        errors="coerce"
    )

    # 6. Remove duplicates
    df = df.drop_duplicates(subset=["job_id"])

    # 7. Select final columns
    final_columns = [
        "job_id",
        "company",
        "job_title",
        "location",
        "skills",
        "posted_date"
    ]

    return df[final_columns]
