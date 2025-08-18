from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from api.service import automation_ai, categorize_ai
import pandas as pd

router = APIRouter()

@router.post("/generate-summary")
def generate_summary(file: UploadFile = File(...)):
    df = pd.read_csv(file.file,header=0,sep=";")
    return  automation_ai(df)

@router.post("/categorize-tickets")
def generate_categorize(file: UploadFile = File(...)):
    df = pd.read_csv(file.file,header=0,sep=";")
    return  categorize_ai(df)
