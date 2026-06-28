import os
import sys

# --- DEFENSIVE ENVIRONMENTAL WORKAROUND ---
# Safely clear stale SSL_CERT_FILE pointers preventing local HTTPX loops from initializing
if "SSL_CERT_FILE" in os.environ:
    del os.environ["SSL_CERT_FILE"]
# ------------------------------------------

# Now import the remaining libraries safely
from google.cloud import bigquery
from langchain_ollama import OllamaLLM
from langchain_core.prompts import ChatPromptTemplate

# ... rest of your script remains exactly the same ...

# 1. Environment Setup (Replicated from your working PySpark configuration)
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.join(project_root, "config", "gcp_credentials.json")

def fetch_sponsor_data(project_id: str, dataset_id: str, table_id: str, limit: int = 5):
    """
    Fetches clean sponsor records from BigQuery to feed into the AI context.
    """
    client = bigquery.Client(project=project_id)
    
    query = f"""
        SELECT Group_ID, Sponsor_Code, Enrollment_Date, Member_Count
        FROM `{project_id}.{dataset_id}.{table_id}`
        LIMIT {limit}
    """
    
    print(f"Executing cloud query on {dataset_id}.{table_id}...")
    query_job = client.query(query)
    results = query_job.result()
    
    data_records = []
    for row in results:
        record = f"Sponsor Code: {row.Sponsor_Code} | Group ID: {row.Group_ID} | Date: {row.Enrollment_Date} | Members: {row.Member_Count}"
        data_records.append(record)
        
    return "\n".join(data_records)

if __name__ == "__main__":
    PROJECT_ID = "mapproject-165119"  
    DATASET_ID = "portfolio_analytics"
    TABLE_ID = "clean_sponsor_data"
    
    try:
        # Let's pull 30 rows instead of 5 so Llama has actual trends to analyze
        context_data = fetch_sponsor_data(PROJECT_ID, DATASET_ID, TABLE_ID, limit=30)
        print("\n--- Data Successfully Retrieved for AI Context ---")
    except Exception as e:
        print(f"\nError connecting to BigQuery: {e}")
        sys.exit(1)

    # ==========================================
    # NEW AI LAYERING STARTS HERE
    # ==========================================

    print("\nConnecting to local Llama 3 instance on RTX GPU...")
    # Initialize the local model. A low temperature (0.1) keeps it strict and prevents hallucination.
    llm = OllamaLLM(model="llama3", temperature=0.1)

    # Design the system prompt to instruct the model how to act
    prompt_template = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a professional Plan Sponsor Reporting Analytics Assistant. "
            "You are provided with a snapshot of clean data pulled directly from a GCP BigQuery warehouse. "
            "Analyze the data snapshot below and answer the user's question accurately based only on what is visible.\n\n"
            "### BIGQUERY DATA SNAPSHOT ###\n{context}"
        )),
        ("user", "{question}")
    ])

    # Chain the prompt template directly into the LLM engine
    ai_chain = prompt_template | llm

    # Start an interactive terminal loop to ask questions
    print("\n==================================================")
    print("GCP Pipeline AI Interface Active.")
    print("Example questions you can ask:")
    print(" - 'Which unique sponsor codes are present in this data?'")
    print(" - 'Calculate the total sum of members across all groups.'")
    print("==================================================")

    while True:
        try:
            user_question = input("\n[Ask Llama 3]: ")
            if user_question.strip().lower() in ['exit', 'quit']:
                print("Closing interface.")
                break
            if not user_question.strip():
                continue

            print("\nThinking...")
            response = ai_chain.invoke({"context": context_data, "question": user_question})
            print(f"\n[Llama 3 Response]:\n{response}")
            
        except KeyboardInterrupt:
            break