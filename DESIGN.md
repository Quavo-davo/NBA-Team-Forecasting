# System Design

## Goal
Want to make a webscraper that collects data and using airflow to schedule loading and dbt transformation into Bigquery so I can use the data to train my models to forecasting Warriors points and can deploy them with mlflow and fastapi and use champion/challenger model to use the best model for future models.

## Architecture
<!-- Main components and how data flows between them. -->

```mermaid
flowchart TD
    subgraph Orchestration [Docker Container]
        AF[Apache Airflow]
    end

    A[Basketball Reference] -->|Web Scraper| GCS[(GCS / Raw Staging)]
    GCS -->|Load| BQ_Raw[(BigQuery: Raw)]
    BQ_Raw -->|dbt Transformations| BQ_Clean[(BigQuery: Clean & Features)]
    
    AF -.->|Triggers| A
    AF -.->|Triggers| BQ_Clean

    BQ_Clean -->|Training Data| D[ML Training]
    D -->|Logs Metrics & Model| F[MLflow Registry & Monitoring]
    F -->|Loads Prod Model| E["ML Prediction (FastAPI)"]
    BQ_Clean -->|Today's Matchup Features| E
```

## Key Decisions

| Area | Decision | Tradeoff |
|---|---|---|
| Ingestion | Webscraper | Rate limit |
| Storage & quality | using Bigquery data warehouse | Speed |
| Monitoring & recovery | Using MLflow monitoring feature | |

## Failure Handling

| Failure | Mitigation |
|---|---|
| Invalid or missing data | Drop both invalid and missing data or transforming to something like "most frequent" or something similiar |
| Model degradation | Using Champion/challenger model to promote the best model for each data schedule |

## Design Constraints
- Reliability: 
- Performance:
- Cost: Run using free-tier infrastructure.

## Open Questions
-