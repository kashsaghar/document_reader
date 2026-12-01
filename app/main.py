from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import JSONResponse

from app.classifier import classify
from app.detector import detect_type
from app.errors import DocumentError
from app.extractors import extract_text

app = FastAPI(title="Document Reader")

MAX_SIZE = 10 * 1024 * 1024  # 10 MB


@app.exception_handler(DocumentError)
async def handle_document_error(request: Request, exc: DocumentError):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.message})


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    data = await file.read()
    if not data:
        raise DocumentError(400, "The file is empty.")
    if len(data) > MAX_SIZE:
        raise DocumentError(413, "File is larger than 10 MB.")

    kind = detect_type(data)
    text = extract_text(data, kind)
    result = classify(text)

    return {
        "filename": file.filename,
        "file_type": kind,
        "characters_read": len(text),
        "extracted_text_preview": text[:500],
        "classification": result,
    }
