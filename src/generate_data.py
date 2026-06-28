import os
import random
from datetime import datetime, timedelta
import pandas as pd

def generate_mock_data(output_path, num_rows=250000):
    print(f"Generating {num_rows} rows of messy enterprise mock data...")
    
    group_ids = [f"GRP-{random.randint(10000, 99999)}" for _ in range(50)]
    # Fictional enterprise sponsor codes with messy spacing and casing anomalies
    sponsor_names = ["Apex_Health", "APEX_HEALTH   ", "apex_health", "Vertex_Care", "VERTEX   ", "Zenith_Direct", "Unknown"]
    
    data = []
    start_date = datetime(2024, 1, 1)
    
    for i in range(num_rows):
        # Inconsistent Group IDs
        group = random.choice(group_ids) if random.random() > 0.02 else None
        
        # Inconsistent Date Formats to simulate legacy system text dumps
        days_offset = random.randint(0, 800)
        pure_date = start_date + timedelta(days=days_offset)
        
        date_rand = random.random()
        if date_rand < 0.60:
            date_str = pure_date.strftime("%Y-%m-%d")
        elif date_rand < 0.90:
            date_str = pure_date.strftime("%m/%d/%Y")
        elif date_rand < 0.97:
            date_str = pure_date.strftime("%d-%b-%Y") # e.g., 14-Apr-2025
        else:
            date_str = None # Missing date anomaly
            
        # Inconsistent Casing and White Space
        sponsor = random.choice(sponsor_names)
        
        # Member Counts with anomaly codes
        member_rand = random.random()
        if member_rand < 0.98:
            members = random.randint(5, 5000)
        elif member_rand < 0.99:
            members = -999 # Common legacy code placeholder for systemic errors
        else:
            members = None
            
        data.append([group, date_str, sponsor, members])
        
    df = pd.DataFrame(data, columns=["Group_ID", "Enrollment_Date", "Sponsor_Code", "Member_Count"])
    df.to_csv(output_path, index=False)
    print(f"File successfully created at: {output_path}")

if __name__ == "__main__":
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_file = os.path.join(project_root, "data", "raw_sponsor_data.csv")
    generate_mock_data(output_file)