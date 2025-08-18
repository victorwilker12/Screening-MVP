import os

import boto3
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))
db = client['tickets']

client = boto3.client('bedrock-runtime',
                      aws_access_key_id=os.getenv("AWS_BEDROCK_PUBLIC_KEY"),
                      aws_secret_access_key=os.getenv("AWS_BEDROCK_SECRET_KEY"),
                      region_name="us-east-1")
model_id = "us.meta.llama3-3-70b-instruct-v1:0"
