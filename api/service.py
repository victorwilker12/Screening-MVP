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
custom_llm = BedrockLLM(
    aws_access_key_id=os.getenv("AWS_BEDROCK_PUBLIC_KEY"),
    aws_secret_access_key=os.getenv("AWS_BEDROCK_SECRET_KEY"),
    region_name="us-east-1",
    provider="meta",
    model_id="us.meta.llama3-3-70b-instruct-v1:0",
    model_kwargs={"temperature": 0.5},
    max_tokens=8192,
    streaming=True,
)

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
    template_categories = f"""
        Analyze the DATA list of tickets and classify each ticket into one of the predefined categories: {categories}.
        Tickets DATA:
        {dataframe}
        Respond only with a complete JSON in Portuguese, without any additional explanations.  
        The JSON must contain exclusively the fields: ticket_id and categoria to all tickets.
        its one JSON
    """
    prompt = PromptTemplate(
        input_variables=["df_json","categories"],
        template=template_categories
    )
    final_prompt = prompt.format(df_json=dataframe.to_json(),categories=categories)
    return custom_llm.invoke(final_prompt)


def automation_ai(dataframe):
    categories = "tipo_solicitacao"
    try:
        print(generate_categories(dataframe,categories))
        return 'teste'
    except Exception as e:
        raise Exception(f"Error in generate Report via AI : {e}")
