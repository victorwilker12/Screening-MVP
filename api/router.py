from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from service import automation_ai, categorize_ai
import pandas as pd

router = APIRouter()

@router.post("/generate-report")
async def generate_report_ai(file: UploadFile = File(...)):
    df = pd.read_csv(file.file,header=0,sep=";")
    return  automation_ai(df)

@router.post("/categorize-tickets")
async def generate_categorize(file: UploadFile = File(...)):
    df = pd.read_csv(file.file,header=0,sep=";")
    return  categorize_ai(df)
