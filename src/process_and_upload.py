import os
import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim, upper, regexp_replace, coalesce, try_to_date

# --- CONFIGURATION ---
PROJECT_ID = "mapproject-165119"
BUCKET_NAME = "pyspark-gcp-pipeline-bishop"
DATASET_ID = "portfolio_analytics"
TABLE_ID = "clean_sponsor_data"
# ---------------------

# 1. Environment Setup for Windows Spark and GCP Credentials
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.environ["HADOOP_HOME"] = os.path.join(project_root, "hadoop")
sys.path.append(os.path.join(os.environ["HADOOP_HOME"], "bin"))

# Force Spark to use the active Conda Python environment
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

# Point Google Cloud libraries to your secure credentials key
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = os.path.join(project_root, "config", "gcp_credentials.json")

def main():
    print("Initializing PySpark ETL Process Engine...")
    
    spark = SparkSession.builder \
        .appName("EnterpriseSponsorDataPipeline") \
        .master("local[*]") \
        .getOrCreate()
    
    raw_data_path = os.path.join(project_root, "data", "raw_sponsor_data.csv")
    print(f"Reading raw data from: {raw_data_path}")
    
    df = spark.read.csv(raw_data_path, header=True, inferSchema=True)
    
    print("\nBeginning professional-grade data cleansing transformations...")
    
    # --- DEFENSIFELY REMOVE INVISIBLE NON-BREAKING SPACES (\u00a0) ---
    df_sanitized = df.withColumn("Group_ID", regexp_replace(col("Group_ID"), r"[\u00a0\xa0\s]", "")) \
                     .withColumn("Enrollment_Date", regexp_replace(col("Enrollment_Date"), r"[\u00a0\xa0\s]", "")) \
                     .withColumn("Sponsor_Code", regexp_replace(col("Sponsor_Code"), r"[\u00a0\xa0\s]", ""))

    # Standardize Sponsor Codes
    clean_df = df_sanitized.withColumn(
        "Sponsor_Code_Clean",
        regexp_replace(upper(trim(col("Sponsor_Code"))), "[ -]", "_")
    )
    
    # Advanced Date Parsing
    clean_df = clean_df.withColumn(
        "Enrollment_Date_Clean",
        coalesce(
            try_to_date(col("Enrollment_Date"), "yyyy-MM-dd"),
            try_to_date(col("Enrollment_Date"), "MM/dd/yyyy"),
            try_to_date(col("Enrollment_Date"), "dd-MMM-yyyy")
        )
    )
    
    # Filter out toxic anomaly placeholder records
    clean_df = clean_df.filter(
        (col("Member_Count").isNotNull()) & (col("Member_Count") != -999)
    )
    
    # Final Structured Schema Selection
    final_df = clean_df.select(
        col("Group_ID"),
        col("Sponsor_Code_Clean").alias("Sponsor_Code"),
        col("Enrollment_Date_Clean").alias("Enrollment_Date"),
        col("Member_Count")
    )
    
    # Save local CSV copy as a standard, clean UTF-8 file
    local_output_dir = os.path.join(project_root, "data", "clean_sponsor_data.csv")
    print(f"Saving a local copy of clean data to: {local_output_dir}")
    
    local_pandas = final_df.toPandas()
    local_pandas.to_csv(
        local_output_dir, 
        index=False, 
        encoding="utf-8", 
        lineterminator="\n"
    )
    
    # --- GOOGLE CLOUD STORAGE UPLOAD ---
    print(f"\nUploading clean data to GCS Bucket: {BUCKET_NAME}...")
    try:
        from google.cloud import storage
        storage_client = storage.Client()
        bucket = storage_client.bucket(BUCKET_NAME)
        blob = bucket.blob("landing_zone/clean_sponsor_data.csv")
        blob.upload_from_filename(local_output_dir)
        print("Cloud upload completed successfully! File archived in GCS.")
        
    except Exception as e:
        print(f"[ERROR] GCS upload failed: {e}")
        return

    # --- BIGQUERY DATA WAREHOUSE LOAD ---
    print(f"\nInitializing BigQuery Warehouse Load Engine for project: {PROJECT_ID}...")
    try:
        from google.cloud import bigquery
        bq_client = bigquery.Client(project=PROJECT_ID)
        
        dataset_ref = bq_client.dataset(DATASET_ID)
        table_ref = dataset_ref.table(TABLE_ID)
        
        # Configure robust load parameters now that data presence is verified
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,      # Skip the header row
            autodetect=True,          # Let BigQuery match strings dynamically by name
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE, # Clear and reload
        )
        
        gcs_uri = f"gs://{BUCKET_NAME}/landing_zone/clean_sponsor_data.csv"
        print(f"Streaming sanitized data from GCS storage lake: {gcs_uri} into BigQuery...")
        
        load_job = bq_client.load_table_from_uri(
            gcs_uri, table_ref, job_config=job_config
        )
        
        load_job.result()
        print(f"Success! Loaded {load_job.output_rows} rows into '{DATASET_ID}.{TABLE_ID}'.")
        
    except Exception as e:
        print(f"[ERROR] BigQuery load engine encountered an exception: {e}")
        
    finally:
        spark.stop()
        print("\nSpark Session stopped safely.")

if __name__ == "__main__":
    main()