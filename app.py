import requests
import streamlit as st
import pandas as pd

st.title("Screening-MVP")

uploaded_file = st.file_uploader("Choose a file", type=["csv", "txt"])

if uploaded_file is not None:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file,header=0,sep=";")
        files = {"file": (uploaded_file.name, uploaded_file, "text/csv")}
        response = requests.post("http://localhost:8000/generate_feedback/", files=files)
        st.dataframe(df)
    else:
        text_data = uploaded_file.read().decode("utf-8")
        st.text_area("File Content", text_data, height=300)