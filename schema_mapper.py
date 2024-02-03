import openai
import os
import json
from db import db_session

OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
openai.api_key = os.getenv('OPENAI_API_KEY')

def propose_mapping(provider, columns):
    prompt = f"""
Given the following columns from provider '{provider}': {columns}, map them to the canonical insurance claim schema: ['claim_id', 'provider_id', 'patient_id', 'date_of_service', 'amount', 'diagnosis', ...].
Respond as JSON: {{'provider_column':'canonical_column', ... }}.
"""
    response = openai.ChatCompletion.create(
        model=OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=500,
    )
    mapping = response['choices'][0]['message']['content']
    try:
        return json.loads(mapping)
    except:
        print('AI mapping parsing failed. Raw:', mapping)
        return None

def map_new_envelopes(db_path='claims.db'):
    with db_session(db_path) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, provider, columns FROM envelopes WHERE mapping_confirmed=0")
        for eid, provider, columns in cur.fetchall():
            mapping = propose_mapping(provider, columns.split(','))
            if mapping:
                cur.execute("INSERT INTO mappings (envelope_id, mapping_json, confirmed) VALUES (?, ?, 0)", (eid, json.dumps(mapping)))

if __name__ == "__main__":
    map_new_envelopes()