import boto3
import pandas as pd
import json
import os
from db import db_session

def get_confirmed_envelopes(db_path='claims.db'):
    with db_session(db_path) as conn:
        cur = conn.cursor()
        cur.execute('''SELECT e.filename, m.mapping_json FROM envelopes e
                       JOIN mappings m ON e.id=m.envelope_id
                       WHERE e.mapping_confirmed=1 AND m.confirmed=1
                       AND (e.filename NOT NULL)
                       ''')
        return cur.fetchall()

def fetch_file_from_s3(bucket, key):
    s3 = boto3.client('s3')
    local = f"/tmp/{os.path.basename(key)}"
    s3.download_file(bucket, key, local)
    return local

def apply_mapping(df, mapping):
    canonical_cols = ['claim_id','provider_id','patient_id','date_of_service','amount','diagnosis']
    df2 = pd.DataFrame()
    for c, canon in mapping.items():
        if canon in canonical_cols and c in df.columns:
            df2[canon] = df[c]
    for canon in canonical_cols:
        if canon not in df2:
            df2[canon] = None
    return df2[canonical_cols]

def write_delta_to_s3(df, bucket, key_prefix):
    s3 = boto3.client('s3')
    outname = os.path.join(key_prefix, 'claims_delta.csv')
    tmpfile = '/tmp/claims_delta.csv'
    df.to_csv(tmpfile, index=False)
    s3.upload_file(tmpfile, bucket, outname)
    return outname

def main(bucket, key_prefix, db_path='claims.db'):
    for filename, mapping_json in get_confirmed_envelopes(db_path):
        mapping = json.loads(mapping_json)
        local = fetch_file_from_s3(bucket, filename)
        if filename.endswith('.csv'):
            df = pd.read_csv(local)
        else:
            df = pd.read_excel(local)
        normalized = apply_mapping(df, mapping)
        normed = normalize_claims(normalized)
        outkey = write_delta_to_s3(normed, bucket, key_prefix)
        print(f'Wrote delta: {outkey}')

def normalize_claims(df):
    # Example normalization - remove $ in amount, parse date
    df['amount'] = df['amount'].astype(str).str.replace('$','', regex=False).astype(float)
    df['date_of_service'] = pd.to_datetime(df['date_of_service'])
    return df

if __name__ == '__main__':
    import sys
    bucket = sys.argv[1]
    key_prefix = sys.argv[2]
    main(bucket, key_prefix)
