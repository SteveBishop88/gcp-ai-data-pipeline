# Full-Stack PySpark & GCP AI Analytics Pipeline

An end-to-end semantic data engineering and analytics pipeline. This architecture processes large-scale plan sponsor metrics using PySpark, warehouses the clean data in Google Cloud BigQuery, and leverages a local LLM via FastAPI to dynamically translate natural language questions into executable GoogleSQL.

## 🏗️ Architecture Overview

1. **Data Ingestion & ETL (`src/`)**: PySpark handles localized data ingestion, schema enforcement, and cleaning before shipping optimized records directly to GCP BigQuery.
2. **Semantic AI Layer (`src/app.py`)**: A FastAPI backend running LangChain and a local Ollama `llama3` instance. It maps user questions to the BigQuery schema, generates standard GoogleSQL dynamically, and passes query contexts back to the LLM for plain-text prose insights.
3. **User Interface Dashboard (`ui/`)**: A modern Next.js frontend web interface built to issue natural language analytics requests and trace the pipeline's dynamic SQL lineage in real time.

## 🚀 Technical Stack
* **Data Processing**: PySpark, Apache Hadoop (Winutils)
* **Cloud Warehouse**: Google Cloud Platform (BigQuery)
* **Backend API**: FastAPI, Pydantic, Uvicorn
* **AI Orchestration**: LangChain, Ollama (Llama3)
* **Frontend Dashboard**: Next.js, React, TailwindCSS, TypeScript

## 🔒 Security Note
All sensitive infrastructure components, service account keys (`gcp_credentials.json`), and environment variables are strictly restricted and isolated locally via `.gitignore` configurations.