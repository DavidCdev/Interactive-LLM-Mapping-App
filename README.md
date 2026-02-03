# Claims Envelope Extractor & Normalization Microservice

## System Overview
This system automates the extraction, review, mapping, and normalization of claim "envelope" data files (CSV/XLSX) from S3, and manages delta updates back to S3. 

**Architecture:**

```mermaid
graph TD;
    S3[Provider Data in S3] -->|Scan| Scanner;
    Scanner -->|Envelope| SQLite[(Envelope/Mappings DB)];
    Scanner -->|Envelope| SchemaMapper[OpenAI Schema Mapper];
    SchemaMapper --> SQLite;
    SQLite -->|Pending/Proposed Mapping| TkinterUI[Desktop Human Review];
    TkinterUI --> SQLite;
    SQLite -->|Confirmed| Normalizer;
    Normalizer -->|Delta Table| S3_Delta[S3 Normalized Deltas];
```

---

## Envelope Extraction (S3 Scanning)
Run `s3_scanner.py` periodically to scan an S3 bucket for new claim/provider files. It logs envelope metadata (filename, inferred provider, columns) to a local SQLite database.

```python
# Example usage
python s3_scanner.py my-claims-bucket claims_prefix/

# Result
Discovered file: acme_claims_2024.csv
Scan complete. New files found.
```

---

## AI-Powered Schema Mapping
Run `schema_mapper.py` to generate OpenAI LLM-based canonical mappings for any new or unconfirmed provider schemas.

```python
python schema_mapper.py
# -> automatically proposes column mappings using OpenAI, stored in DB
```

---

## Desktop Review (Tkinter UI)
Human reviewers launch `review_ui.py` to confirm or edit proposed provider-to-canonical column mappings:

| ![Tkinter Mapping Review](docs/mockup_review_ui.png) |
|:---:|
|*Figure: Mapping GUI mockup. Provider columns on left, mapped canonical schema on right. User edits/accepts mapping and confirms changes.*|

---

## Data Normalization & Delta Update
Run `normalizer.py` to fetch confirmed mapping files, apply human-reviewed/canonical mappings and normalization, and write a normalized delta claims table to S3.

```python
python normalizer.py my-claims-bucket normalized_delta/
# -> Pushes cleaned, canonical records as claims_delta.csv in normalized_delta/
```

---

## Screenshots
![System Overview Diagram](docs/mockup_arch.png)

**Tkinter Review UI:**
![Mapping Review Screenshot](docs/mockup_review_ui.png)
_Editable fields for column mappings._

---

## Requirements & Setup
- Python 3.8+
- boto3, pandas, openai, tkinter (standard), sqlite3 (standard)
- Set OPENAI_API_KEY environment variable for OpenAI schema mapping
- S3 bucket credentials (via AWS_PROFILE/ENV)

Install requirements:
```
pip install boto3 pandas openai
```

---

## Implementation Files
- `s3_scanner.py`: Scans S3, logs envelopes
- `schema_mapper.py`: LLM schema mapping
- `review_ui.py`: Tkinter review GUI
- `normalizer.py`: Data normalization & S3 delta update
- `db.py`: Local SQLite DB logic
- `README.md`: (this file)

---

## Mockups Provided
- `docs/mockup_arch.png`: Architecture
- `docs/mockup_review_ui.png`: GUI mapping review

Please replace mockups with real screenshots after initial runs.

---

## Notes
- You may substitute SQLite with your preferred cloud DB (edit `db.py`).
- Make sure to set your AWS and OpenAI credentials correctly.
- For production deployments, orchestrate using cron, Airflow, or your preferred scheduler.

---



