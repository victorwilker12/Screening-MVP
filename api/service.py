import boto3
import json
from dotenv import load_dotenv
import os
from botocore.exceptions import ClientError
import pandas as pd
from langchain_aws import BedrockLLM
from langchain_core.prompts import PromptTemplate

load_dotenv()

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
            "temperature": 0.5,
        }
        request = json.dumps(formatter_request)
        response = client.invoke_model(modelId=model_id, body=request)
        model_response = json.loads(response["body"].read())
        return model_response["generation"].replace('```json','').replace('```','')
    except (ClientError, Exception) as e:
        print(f"ERROR: Can't invoke '{model_id}'. Reason: {e}")


def generate_summary(dataframe):
    prompt_summary = f"""
    <|begin_of_text|><|start_header_id|>system<|end_header_id|>
    Analyze a JSON list of tickets, generate a summary for each ticket in maximum 3 sentences 
    <|eot_id|><|start_header_id|>user<|end_header_id|>
    Tickets JSON:
    {dataframe.to_json()}
    return in portuguese and json only,including only ticket_id and summary
    <|eot_id|><|start_header_id|>assistant<|end_header_id|>
    """
    return request_llm(prompt_summary)

def generate_categories(dataframe,categories):
    prompt = PromptTemplate(
        input_variables=["categories", "dataframe"],
        template="""
            Analyze the DATA list of tickets and classify each ticket into one of the predefined categories: {categories}.
        
            Tickets DATA:
            {dataframe}
        
            Return the result STRICTLY as a valid JSON array in Portuguese.  
            Do not include explanations, text,code, or formatting outside the JSON.  
            Respond only with a complete JSON.
        
            The JSON must contain exclusively these fields for all tickets:
            - "ticket_id"
            - "categoria"
            """
    )
    formatted_prompt = prompt.format(
        categories=dataframe['tipo_solicitacao'].unique(),
        dataframe=dataframe
    )

    # prompt = PromptTemplate(
    #     input_variables=["dataframe","categories"],
    #     template=template_categories
    # )
    # final_prompt = prompt.format(dataframe=dataframe,categories=categories)
    response = custom_llm.invoke(formatted_prompt)
    print(response)
    return response


def automation_ai(dataframe):
    categories = "tipo_solicitacao"
    try:
        generate_categories(dataframe,categories)
        return 'teste'
    except Exception as e:
        raise Exception(f"Error in generate Report via AI : {e}")
