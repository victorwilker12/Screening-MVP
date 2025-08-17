import boto3
import json
from dotenv import load_dotenv
import os
from botocore.exceptions import ClientError
import pandas as pd

load_dotenv()



df = pd.read_csv('mvp/tickets_atendimento_sinteticos_(2).csv')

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
{df}
return in portuguese and json only,including only ticket_id and summary
<|eot_id|><|start_header_id|>assistant<|end_header_id|>
"""

categorias = 'tipo_solicitacao'

formatted_prompt_02 = f"""
<|begin_of_text|><|start_header_id|>system<|end_header_id|>
Analyze a JSON list of tickets and classify each ticket into one of the predefined column categories: {categorias}.
<|eot_id|><|start_header_id|>user<|end_header_id|>
Tickets JSON:
{df}
Return in Portuguese and JSON only, including only ticket_id and categoria.
<|eot_id|><|start_header_id|>assistant<|end_header_id|>
"""


native_request = {
    "prompt": formatted_prompt_02,
    "max_gen_len": 8192,
    "temperature": 0.5,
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
print(response_text.replace("json", "").strip().replace("```", ''))
if response_text.startswith('"') and response_text.endswith('"'):
    response_text = json.loads(response_text)
print(response_text)

