import boto3
import json
from dotenv import load_dotenv
import os
from botocore.exceptions import ClientError
import pandas as pd
from pymongo import MongoClient

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))
db = client['tickets']

def create_profiles_collection(db, collection_name, validator=None):
    if collection_name not in db.list_collection_names():
        if validator:
            db.create_collection(collection_name, validator=validator)
        else:
            db.create_collection(collection_name)
    else:
        print(f"Collection '{collection_name}' already exists.")
def insert_data_to_mongo(db, collection_name, data_frame):
    collection = db[collection_name]
    records = data_frame.to_dict(orient='records')


    collection.insert_many(records)
client = boto3.client('bedrock-runtime',
                      aws_access_key_id=os.getenv("AWS_BEDROCK_PUBLIC_KEY"),
                      aws_secret_access_key=os.getenv("AWS_BEDROCK_SECRET_KEY"),
                      region_name="us-east-1")
model_id = "us.meta.llama3-3-70b-instruct-v1:0"

def request_llm(prompt):
    try:
        formatter_request = {
            "prompt": prompt,
            "max_gen_len": 8192,
            "temperature": 0.1,
        }
        request = json.dumps(formatter_request)
        response = client.invoke_model(modelId=model_id, body=request)
        model_response = json.loads(response["body"].read())
        response_text = model_response["generation"]
        response_text = response_text.replace("json", "").strip().replace("```", '')
        if response_text.startswith('"') and response_text.endswith('"'):
            response_text = json.loads(response_text)
        return response_text
    except (ClientError, Exception) as e:
        print(f"ERROR: Can't invoke '{model_id}'. Reason: {e}")


def generate_summary(dataframe):
    prompt_summary =f"""<|begin_of_text|>
            <|start_header_id|>system<|end_header_id|>
            Analyze the JSON ticket list and generate a VERY SHORT summary (2 sentence VERY SHORT) for each one in English.
            
            ABSOLUTE RULES:
            - Use simple, direct language
            - EXCLUSIVELY JSON format
            - REturn all summaries in respectives ticket_id
            -return response in portuguese
            -response one JSON
            -  Do not include explanations, text,code, or formatting outside the JSON. 
            <|eot_id|>
            <|start_header_id|>user<|end_header_id|>
            Ticket data (JSON):
            {dataframe.to_json(orient='records')}
             The JSON must contain only exclusively these fields :
                  - "ticket_id" 
                  - "summary"
                  
        <|eot_id|><|start_header_id|>assistant<|end_header_id|>
        """

    return request_llm(prompt_summary)

def generate_categories(dataframe,categories):
    prompt_categories = f"""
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
        {dataframe.to_json(orient='records')}
         The JSON must contain exclusively these fields :
            - "ticket_id"
            - "categoria"
        <|eot_id|><|start_header_id|>assistant<|end_header_id|>
        """
    return request_llm(prompt_categories)


def automation_ai(dataframe):
    try:
        df_j = pd.read_json(generate_summary(dataframe))
        df_transform = df_j.iloc[:, 0]
        df_expanded = pd.json_normalize(df_transform)
        df_merged = pd.merge(dataframe, df_expanded, on='ticket_id', how='inner')
        create_profiles_collection(db, "tickets")
        insert_data_to_mongo(db, "tickets", df_merged)
        return json.dumps(json.loads(df_merged.to_json(orient="records")))
    except Exception as e:
        raise Exception(f"Error in generate Report via AI : {e}")


def categorize_ai(dataframe):
    categories = dataframe['tipo_solicitacao'].unique()
    try:
        return generate_categories(dataframe,categories)
    except Exception as e:
        raise Exception(f"Error in generate Report via AI : {e}")
