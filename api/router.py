from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from service import automation_ai
import pandas as pd


router = APIRouter()


@router.post("/generate_report")
def generate_report_ai(file: UploadFile = File(...)):
    df = pd.read_csv(file.file,header=0,sep=";")
    print(df.head())
    if not automation_ai(df):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Not enough data to generate feedback",
        )
    return  {"message": "Report generated" }
