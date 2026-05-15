# Updated upload_to_adls.py - looks in data/ folder for CSVs
from azure.storage.filedatalake import DataLakeServiceClient
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Read credentials from environment variables
STORAGE_ACCOUNT_NAME = os.getenv("AZURE_STORAGE_ACCOUNT", "bnplretailrisk01")
STORAGE_KEY = os.getenv("AZURE_STORAGE_KEY")
CONTAINER_NAME = os.getenv("AZURE_CONTAINER_NAME", "bronze")

def upload_files():
    if not STORAGE_KEY:
        print("❌ Error: AZURE_STORAGE_KEY not found in .env file!")
        return
    
    print(f"✅ Loading credentials from .env file")
    print(f"   Storage Account: {STORAGE_ACCOUNT_NAME}")
    print(f"   Container: {CONTAINER_NAME}\n")
    
    try:
        service_client = DataLakeServiceClient(
            account_url=f"https://{STORAGE_ACCOUNT_NAME}.dfs.core.windows.net",
            credential=STORAGE_KEY
        )
        
        file_system_client = service_client.get_file_system_client(CONTAINER_NAME)
        
        # Upload files
        files = [
            ("data/transactions.csv", "transactions/transactions.csv"),
            ("data/users.csv", "users/users.csv"),
            ("data/products.csv", "products/products.csv"),
            ("bronze/transactions.json", "transactions.json"),
            ("bronze/users.json", "users.json"),
            ("bronze/products.json", "products.json"),
        ]
        
        for local_path, remote_path in files:
            if os.path.exists(local_path):
                file_client = file_system_client.get_file_client(remote_path)
                with open(local_path, 'rb') as file:
                    file_client.upload_data(file.read(), overwrite=True)
                print(f"✅ Uploaded: {local_path}")
            else:
                print(f"⚠️ File not found: {local_path}")
                
        print("\n✅ All files uploaded successfully!")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    upload_files()