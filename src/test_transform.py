from transform import load_raw_json, transform_jobs

raw = load_raw_json()
df = transform_jobs(raw)

print(df.head())
print(df.info())
