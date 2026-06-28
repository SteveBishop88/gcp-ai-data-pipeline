import os
import re
import json
import warnings
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

# --- DEFENSIVE ENVIRONMENTAL WORKAROUND (MUST BE AT ABSOLUTE TOP) ---
if "SSL_CERT_FILE" in os.environ:
    del os.environ["SSL_CERT_FILE"]
# -----------------------------------------------------------------------

from google.cloud import bigquery
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

warnings.filterwarnings("ignore")

# Initialize FastAPI Server
app = FastAPI(title="GCP Sponsor Analytics API")

# Enable CORS Middleware so your future Next.js app can talk to it safely
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Establish Google Cloud Credentials Routing
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.join(project_root, "config", "gcp_credentials.json")

PROJECT_ID = "mapproject-165119"  
DATASET_ID = "portfolio_analytics"
TABLE_ID = "clean_sponsor_data"

# System Prompt detailing our explicit schema structure to help Llama compile accurate syntax
SQL_GENERATION_PROMPT = f"""
You are an expert data engineering assistant translating natural language questions into GoogleSQL for BigQuery.
The target database table is: `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`

The table schema is exactly as follows:
- Sponsor_Code (STRING): The unique identifier for a plan sponsor (e.g., 'APEX_HEALTH', 'VERTEX_CORE', 'UNKNOWN')
- Group_ID (STRING): The identifier for a specific plan sub-group (e.g., 'GRP-12345'). Can be empty/null or contain 'UNKNOWN'.
- Member_Count (INTEGER): The number of active members in that specific row record.
- Enrollment_Date (DATE): The date the record became active formatted as YYYY-MM-DD.

CRITICAL RULES:
1. Return ONLY the raw SQL query string. 
2. DO NOT wrap the code in markdown code blocks like ```sql or ```. Output it as plain text.
3. Do not include any explanations, regular text, or conversational intro/outro.
4. Ensure you use proper BigQuery standard SQL syntax.
5. Always wrap the table name precisely in backticks: `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
"""

class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str
    sources: list[str]

@app.post("/api/query", response_model=QueryResponse)
async def query_warehouse_agent(payload: QueryRequest):
    try:
        user_question = payload.question
        print(f"\n📥 Received Question: '{user_question}'")
        
        # Initialize BigQuery Client live inside request context
        client = bigquery.Client(project=PROJECT_ID)
        
        # --- FIXED: Explicitly define the SQL LLM engine and target prompt structure ---
        sql_llm = OllamaLLM(model="llama3", temperature=0.1)
        sql_prompt = ChatPromptTemplate.from_messages([
            ("system", SQL_GENERATION_PROMPT),
            ("user", "Generate a SQL query to answer this question: {question}")
        ])
        # -------------------------------------------------------------------------------
        
        # 1. Ask Llama to generate the SQL query based on the schema definition
        sql_chain = sql_prompt | sql_llm
        raw_llm_sql = sql_chain.invoke({"question": user_question})
        print(f"🤖 Raw LLM Generated Output:\n{raw_llm_sql}")
        
        # 2. Direct assignment since we are bypassing markdown blocks entirely
        generated_sql = raw_llm_sql.strip()
            
        # Defense logic guarding database layers against destructive injection payloads
        if "delete" in generated_sql.lower() or "drop" in generated_sql.lower():
            raise HTTPException(status_code=400, detail="Destructive SQL operations are prohibited.")
            
        print(f"🔍 Executing Cleaned SQL against BigQuery:\n{generated_sql}")
        
        # 3. Ship dynamic query text off to GCP Warehouse
        query_job = client.query(generated_sql)
        results = query_job.result()
        
        # Convert row iterations into plain dictionaries for structured JSON transport strings
        row_data = [dict(row) for row in results]
        print(f"📊 BigQuery returned {len(row_data)} rows of metrics context.")
        
        # 4. Use LangChain chain-link again to translate raw backend query metrics into a prose insight
        interpretation_llm = OllamaLLM(model="llama3", temperature=0.2)
        interpretation_prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "You are a professional Plan Sponsor Reporting Analytics Assistant. "
                "Review the provided JSON data query results from our warehouse and answer the user's original question clearly. "
                "Keep it professional, concise, and focused precisely on the data values provided."
            )),
            ("user", "Original Question: {question}\nExecuted SQL: {sql}\nJSON Query Results: {data}")
        ])
        
        interpretation_chain = interpretation_prompt | interpretation_llm
        final_prose_answer = interpretation_chain.invoke({
            "question": user_question,
            "sql": generated_sql,
            "data": json.dumps(row_data, default=str)
        })
        
        # Return the clean prose answer along with the pipeline lineage trace to display in the UI console
        return QueryResponse(
            answer=final_prose_answer.strip(),
            sources=[f"Dynamically Executed SQL:\n{generated_sql}"]
        )
        
    except Exception as e:
        print(f"❌ Error during execution: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))