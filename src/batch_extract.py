import time
from extract import extract_jobs

RUNS = 10
WAIT_SECONDS = 60  # Avoid API abuse

def batch_extract():
    print("📦 Starting batch extraction...")

    for i in range(RUNS):
        print(f"🔄 Extraction run {i + 1}/{RUNS}")
        jobs = extract_jobs()
        print(f"📥 Retrieved {len(jobs)} jobs")
        time.sleep(WAIT_SECONDS)

    print("✅ Batch extraction completed successfully")

if __name__ == "__main__":
    batch_extract()
