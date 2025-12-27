import requests
import time
from typing import List, Dict, Optional
from requests.exceptions import RequestException

URL = "https://remoteok.com/api"
HEADERS = {
    "User-Agent": "Mozilla/5.0"
}

def extract_jobs(
    keyword: Optional[str] = None,
    retries: int = 3,
    delay: int = 3
) -> List[Dict]:
    """
    Extract job listings from the RemoteOK API.

    Args:
        keyword (str, optional): Filter jobs by keyword in job title.
        retries (int): Number of retry attempts.
        delay (int): Base delay between retries (seconds).

    Returns:
        List[Dict]: List of job dictionaries.
    """

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(URL, headers=HEADERS, timeout=30)
            response.raise_for_status()

            data = response.json()

            # First element is metadata, skip it
            jobs = data[1:] if isinstance(data, list) else []

            if keyword:
                keyword = keyword.lower()
                jobs = [
                    job for job in jobs
                    if keyword in str(job.get("position", "")).lower()
                ]

            return jobs

        except RequestException as error:
            print(f"⚠️ Attempt {attempt}/{retries} failed: {error}")
            time.sleep(delay * attempt)

    print("❌ All retries failed. No data extracted.")
    return []
