import os
import time
import requests
from fastapi import APIRouter, UploadFile, File, HTTPException

router = APIRouter()

@router.post("/ocr")
async def ocr(file: UploadFile = File(...)):
    endpoint = os.getenv("AZURE_OCR_ENDPOINT")
    key = os.getenv("AZURE_OCR_KEY")

    if not endpoint or not key:
        raise HTTPException(status_code=500, detail="Azure OCR API credentials not set.")

    url = f"{endpoint}/vision/v3.2/read/analyze"

    headers = {
        "Ocp-Apim-Subscription-Key": key,
        "Content-Type": "application/octet-stream"
    }

    image = await file.read()

    # Step 1: Send image
    response = requests.post(url, headers=headers, data=image)

    if response.status_code != 202:
        raise HTTPException(status_code=500, detail=response.text)

    # Step 2: Get operation URL
    operation_url = response.headers["Operation-Location"]

    # Step 3: Poll result
    while True:
        result = requests.get(
            operation_url,
            headers={"Ocp-Apim-Subscription-Key": key}
        ).json()

        status = result.get("status")

        if status == "succeeded":
            break
        elif status == "failed":
            raise HTTPException(status_code=500, detail="OCR processing failed")

        time.sleep(1)

    # Step 4: Extract text
    text = " ".join(
        line["text"]
        for page in result["analyzeResult"]["readResults"]
        for line in page["lines"]
    )

    return {
        "text": text,
        "data_from_api": result
    }
