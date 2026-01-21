from fastapi import FastAPI, File, UploadFile
import numpy as np
from io import BytesIO
from PIL import Image
import tensorflow as tf
import requests
import uvicorn

app = FastAPI()

endpoint = "http://localhost:8501/v1/models/potato_disease_model:predict"


CLASS_NAME = ['Potato___Early_blight', 'Potato___Late_blight', 'Potato___healthy']

@app.get("/ping")
async def ping():
    return {"message": "pong"}

def read_file_as_image(data) -> np.ndarray:
    img = Image.open(BytesIO(data))
    img_array = np.array(img)
    return img_array

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    image = read_file_as_image(await file.read())
    img_batch = np.expand_dims(image, axis=0)

    json_data = {"instances": img_batch.tolist()}
    response = requests.post(endpoint, json=json_data)
    predictions = response.json()["predictions"]

    predicted_class = CLASS_NAME[np.argmax(predictions[0])]
    confidence = np.max(predictions[0])

    return {"predicted_class": predicted_class, "confidence": float(confidence)}

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)