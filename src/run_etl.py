from extract import extract_jobs
from transform import transform_jobs
from load import load_jobs

def run_etl():
    print("🚀 Starting ETL pipeline...")

    try:
        # Extract
        raw_jobs = extract_jobs()
        print(f"📥 Extracted {len(raw_jobs)} jobs")

        if not raw_jobs:
            print("⚠️ No data extracted. Stopping pipeline.")
            return

        # Transform
        df = transform_jobs(raw_jobs)
        print(f"🧹 Transformed {len(df)} records")

        # Load
        load_jobs(df)
        print("✅ ETL pipeline completed successfully")

    except Exception as error:
        print(f"❌ ETL pipeline failed: {error}")

if __name__ == "__main__":
    run_etl()
