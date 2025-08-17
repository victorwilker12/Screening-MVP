import boto3
import json
from dotenv import load_dotenv
import os

load_dotenv() # This loads variables from .env into os.environ

from botocore.exceptions import ClientError

import pandas as pd

df = pd.read_csv('mvp/tickets_atendimento_sinteticos_(2).csv')
df_json = df.to_json(orient="records", force_ascii=False, indent=2)
client = boto3.client('bedrock-runtime',
                      aws_access_key_id=os.getenv("AWS_BEDROCK_PUBLIC_KEY"),
                      aws_secret_access_key=os.getenv("AWS_BEDROCK_SECRET_KEY"),
                      region_name="us-east-1")

model_id = "us.meta.llama3-3-70b-instruct-v1:0"


prompt = "Describe the purpose of a 'hello world' program in one line."

categorias="tipo_solicitacao"
formatted_prompt = f"""
<|begin_of_text|><|start_header_id|>system<|end_header_id|>
Analyze a JSON list of tickets, generate a summary for each ticket in maximum 3 sentences 
<|eot_id|><|start_header_id|>user<|end_header_id|>
Tickets JSON:
{df_json}
return in portuguese and json only
<|eot_id|><|start_header_id|>assistant<|end_header_id|>
"""

native_request = {
    "prompt": formatted_prompt,
    "max_gen_len": 8192,
    "temperature": 0.1,
}


request = json.dumps(native_request)

try:
    response = client.invoke_model(modelId=model_id, body=request)

except (ClientError, Exception) as e:
    print(f"ERROR: Can't invoke '{model_id}'. Reason: {e}")
    exit(1)


model_response = json.loads(response["body"].read())

# Extract and print the response text.
response_text = model_response["generation"]
print(response_text)

