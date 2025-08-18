import boto3
import json
from dotenv import load_dotenv
import os
from botocore.exceptions import ClientError
import pandas as pd

load_dotenv()



df = pd.read_csv('tickets_atendimento_sinteticos_(2).csv',header=0,sep=";")

client = boto3.client('bedrock-runtime',
                      aws_access_key_id=os.getenv("AWS_BEDROCK_PUBLIC_KEY"),
                      aws_secret_access_key=os.getenv("AWS_BEDROCK_SECRET_KEY"),
                      region_name="us-east-1")

model_id = "us.meta.llama3-3-70b-instruct-v1:0"


prompt_summary =f"""
    <|begin_of_text|>
    <|start_header_id|>system<|end_header_id|>
    Analyze the JSON ticket list and generate a VERY SHORT summary (2 sentence VERY SHORT) for each one in English.
    
    ABSOLUTE RULES:
    - Use simple, direct language
    - Include all tickets
    - EXCLUSIVELY JSON format
    - REturn all summaries in respectives ticket_id
    -return response in portuguese
    -response one JSON
    -  Do not include explanations, text,code, or formatting outside the JSON. 
    <|eot_id|>
    <|start_header_id|>user<|end_header_id|>
    Ticket data (JSON):
    {df.to_json(orient='records')}
     The JSON must contain exclusively these fields :
            - "ticket_id"
            - "summary"
<|eot_id|><|start_header_id|>assistant<|end_header_id|>
"""

categories = df['tipo_solicitacao'].unique()

prompt_categories =  f"""
<|begin_of_text|>
<|start_header_id|>system<|end_header_id|>
Analyze the list of tickets in JSON and classify each one EXCLUSIVELY into the predefined categories: {categories}.  
    
    ABSOLUTE RULES:
    - Use ONLY the provided categories: {categories}.
    - Include ALL tickets in the output.
    - STRICTLY follow the specified output format.
    -  Do not include explanations, text,code, or formatting outside the JSON. 
    -return response in portuguese 
    
    <|eot_id|>
    <|start_header_id|>user<|end_header_id|>
    Ticket data (JSON):
    {df.to_json(orient='records')}
     The JSON must contain exclusively these fields :
        - "ticket_id"
        - "categoria"
    <|eot_id|><|start_header_id|>assistant<|end_header_id|>
    """


native_request = {
    "prompt": prompt_summary,
    "max_gen_len": 8192,
    "temperature": 0.0,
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
response_text =response_text.replace("json", "").strip().replace("```", '')
if response_text.startswith('"') and response_text.endswith('"'):
    response_text = json.loads(response_text)
print(response_text)
df_j = pd.read_json(response_text)
print(df_j)
