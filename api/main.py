import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile

from engine.workflows.doc_to_chunks import process_document

app = FastAPI()


@app.post("/process")
async def process_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="File must be a PDF")

    # save to a temp path
    temp_name = f"{uuid.uuid4()}.pdf"
    temp_path = Path("uploads") / temp_name
    temp_path.parent.mkdir(exist_ok=True)

    with temp_path.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # run pipeline
    try:
        result = process_document(
            input_file=temp_path,
            use_vlm="image_pages",  # change if you want
        )

        return result
    finally:
        # cleanup
        if temp_path.exists():
            temp_path.unlink()
