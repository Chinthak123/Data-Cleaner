from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import pandas as pd
import numpy as np
import os
from database import init_db, save_file_record

app = FastAPI()
init_db()
os.makedirs("data", exist_ok=True)

@app.get("/")
async def root():
    return FileResponse("index.html")

@app.get("/files")
async def list_files():
    files = [f for f in os.listdir("data") if f.endswith(".csv")]
    return {"files": files}

@app.post("/upload")
async def upload_data(file: UploadFile = File(...)):
    file_path = f"data/{file.filename}"
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
    save_file_record(file.filename)
    return {"message": "Uploaded", "filename": file.filename}

@app.post("/clean")
async def clean_data(action: str = Form(...), filename: str = Form(...)):
    file_path = f"data/{filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail=f"File '{filename}' not found. Please upload a file first.")
    
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")
    
    if action == "remove_duplicates": df = df.drop_duplicates()
    elif action == "drop_nulls": df = df.dropna()
    elif action == "fill_median":
        cols = df.select_dtypes(include=[np.number]).columns
        df[cols] = df[cols].fillna(df[cols].median())
    elif action == "strip_whitespace":
        df = df.map(lambda x: x.strip() if isinstance(x, str) else x)
    elif action == "remove_outliers":
        for col in df.select_dtypes(include=[np.number]).columns:
            Q1, Q3 = df[col].quantile([0.25, 0.75])
            IQR = Q3 - Q1
            df = df[(df[col] >= Q1 - 1.5 * IQR) & (df[col] <= Q3 + 1.5 * IQR)]
            
    df.to_csv(f"data/cleaned_{filename}", index=False)
    return {"status": "success", "preview": df.head(5).to_dict(orient="records")}