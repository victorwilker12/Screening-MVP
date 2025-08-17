from dotenv import load_dotenv
import os

load_dotenv() # This loads variables from .env into os.environ

db_url = os.getenv("AWS_BEDROCK_PUBLIC_KEY")
print(f"Database URL: {db_url}")
