import os
import sys

# 1. Point Spark to our local Windows Hadoop/Winutils helper
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
os.environ["HADOOP_HOME"] = os.path.join(project_root, "hadoop")
sys.path.append(os.path.join(os.environ["HADOOP_HOME"], "bin"))

# 2. FORCE Spark to use the exact Python executable from this active Conda environment
os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

# 3. Import PySpark after setting the environment variables
from pyspark.sql import SparkSession

def main():
    print("Initializing local Spark Session...")
    
    # Create the SparkSession
    spark = SparkSession.builder \
        .appName("LocalTestPipeline") \
        .master("local[*]") \
        .getOrCreate()
    
    print("Spark Session successfully created!")
    print(f"Spark Version: {spark.version}")
    
    # Create a small sample DataFrame to prove the data engine works
    data = [("Data Science", 2026), ("Data Engineering", 2026), ("Cloud Architecture", 2026)]
    columns = ["Skill", "Year"]
    
    df = spark.createDataFrame(data, schema=columns)
    df.show()
    
    # Clean up and close the local session
    spark.stop()
    print("Spark Session stopped safely.")

if __name__ == "__main__":
    main()