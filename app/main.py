from fastapi import FastAPI, UploadFile, File

app = FastAPI(title="Document Reader")

MAX_SIZE = 10 * 1024 * 1024  # 10 MB


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    data = await file.read()
    return {"filename": file.filename, "size_bytes": len(data)}
