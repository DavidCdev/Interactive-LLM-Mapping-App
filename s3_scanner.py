import boto3
import pandas as pd
import os
import re
from db import init_db, db_session

def infer_provider(filename):
    # Simple provider inference: parse prefix from filename, e.g., 'acme_claims_2024.csv' -> 'acme'
    return re.split(r'[_-]', os.path.basename(filename))[0].lower()

def scan_bucket(bucket_name, prefix='', db_path='claims.db'):
    s3 = boto3.client('s3')
    init_db(db_path)
    paginator = s3.get_paginator('list_objects_v2')
    found = False
    for page in paginator.paginate(Bucket=bucket_name, Prefix=prefix):
        for obj in page.get('Contents', []):
            key = obj['Key']
            if not (key.endswith('.csv') or key.endswith('.xlsx')):
                continue
            print(f"Discovered file: {key}")
            # Fetch head, sample schema
            obj_local = f"/tmp/{os.path.basename(key)}"
            s3.download_file(bucket_name, key, obj_local)
            if key.endswith('.csv'):
                df = pd.read_csv(obj_local, nrows=1)
            elif key.endswith('.xlsx'):
                df = pd.read_excel(obj_local, nrows=1)
            provider = infer_provider(key)
            with db_session(db_path) as conn:
                cur = conn.cursor()
                cur.execute("SELECT 1 FROM envelopes WHERE filename=?", (key,))
                if cur.fetchone():
                    continue  # Already processed
                cur.execute(
                    "INSERT INTO envelopes (filename, provider, columns) VALUES (?, ?, ?)",
                    (key, provider, ','.join(df.columns)))
                found = True
    return found

if __name__ == '__main__':
    from sys import argv
    # Usage: python s3_scanner.py <bucket> [prefix]
    bucket = argv[1]
    prefix = argv[2] if len(argv) > 2 else ''
    changed = scan_bucket(bucket, prefix)
    print('Scan complete. New files found.' if changed else 'No new files found.')



