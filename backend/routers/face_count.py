from fastapi import APIRouter, UploadFile, File, HTTPException
import os
import requests
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

router = APIRouter()


@router.post("/count-faces")
async def count_faces(file: UploadFile = File(...)):

    subscription_key = os.getenv("AZURE_FACE_KEY")
    endpoint = os.getenv("AZURE_FACE_ENDPOINT")

    if not subscription_key or not endpoint:
        raise HTTPException(
            status_code=500,
            detail="Azure Face API credentials not set."
        )

    face_api_url = f"{endpoint}/face/v1.0/detect"

    headers = {
        "Ocp-Apim-Subscription-Key": subscription_key,
        "Content-Type": "application/octet-stream"
    }

    params = {
        "returnFaceId": "false",
        "returnFaceLandmarks": "true"
    }

    image = await file.read()

    response = requests.post(
        face_api_url,
        params=params,
        headers=headers,
        data=image
    )

    if not response.ok:
        raise HTTPException(status_code=500, detail=response.text)

    faces = response.json()

    return {
        "face_count": len(faces),
        "data_from_api": faces
    }
