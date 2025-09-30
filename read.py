import pyarrow.parquet as pq

# Read Parquet
table = pq.read_table("train-00000-of-00001.parquet")

# Convert to pandas DataFrame
df = table.to_pandas()

# Save to CSV
df.to_csv("output.csv", index=False)
