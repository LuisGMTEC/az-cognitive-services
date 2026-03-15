from fastapi import FastAPI, File, UploadFile
from routers import face_count, ocr

app = FastAPI()

app.include_router(face_count.router)
app.include_router(ocr.router)
