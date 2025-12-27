from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd

from db_config import DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME


# =========================
# DATABASE ENGINE
# =========================
engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)


def load_jobs(df: pd.DataFrame) -> None:
    """
    Load transformed job data into PostgreSQL.

    Expected columns:
    job_id, company, job_title, location, skills, posted_date
    """

    if df.empty:
        print("⚠️ No data to load")
        return

    print(f"📊 Columns received: {df.columns.tolist()}")

    try:
        with engine.begin() as conn:

            # -------------------------
            # LOAD JOBS
            # -------------------------
            print("📤 Loading jobs...")
            for _, row in df.iterrows():
                conn.execute(
                    text("""
                        INSERT INTO jobs (
                            job_id, company, job_title,
                            location, posted_date
                        )
                        VALUES (
                            :job_id, :company, :job_title,
                            :location, :posted_date
                        )
                        ON CONFLICT (job_id) DO UPDATE SET
                            company = EXCLUDED.company,
                            job_title = EXCLUDED.job_title,
                            location = EXCLUDED.location,
                            posted_date = EXCLUDED.posted_date;
                    """),
                    {
                        "job_id": row["job_id"],
                        "company": row["company"],
                        "job_title": row["job_title"],
                        "location": row["location"],
                        "posted_date": row["posted_date"],
                    }
                )

            print("✅ Jobs loaded")

            # -------------------------
            # LOAD SKILLS
            # -------------------------
            print("📤 Loading skills...")
            skills = (
                df["skills"]
                .explode()
                .dropna()
                .unique()
            )

            for skill in skills:
                conn.execute(
                    text("""
                        INSERT INTO skills (skill_name)
                        VALUES (:skill_name)
                        ON CONFLICT (skill_name) DO NOTHING;
                    """),
                    {"skill_name": skill}
                )

            print("✅ Skills loaded")

            # -------------------------
            # LOAD JOB–SKILL MAPPING
            # -------------------------
            print("📤 Loading job–skill mapping...")
            for _, row in df.iterrows():
                for skill in row["skills"]:
                    conn.execute(
                        text("""
                            INSERT INTO job_skills (job_id, skill_id)
                            SELECT :job_id, s.skill_id
                            FROM skills s
                            WHERE s.skill_name = :skill_name
                            ON CONFLICT DO NOTHING;
                        """),
                        {
                            "job_id": row["job_id"],
                            "skill_name": skill
                        }
                    )

            print("✅ Job–skill mapping loaded")

    except SQLAlchemyError as e:
        print("❌ Database error:", e)
