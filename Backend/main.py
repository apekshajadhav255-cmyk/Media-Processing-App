from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import os
import uuid
import subprocess

app = FastAPI()

# Allow frontend connection
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# folders
DOWNLOAD_DIR = "downloads"
OUTPUT_DIR = "outputs"

os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


class MediaRequest(BaseModel):
    url: str
    operation: str


# download video
def download_video(url):
    filename = str(uuid.uuid4()) + ".mp4"
    filepath = os.path.join(DOWNLOAD_DIR, filename)

    r = requests.get(url, stream=True)

    with open(filepath, "wb") as f:
        for chunk in r.iter_content(1024):
            if chunk:
                f.write(chunk)

    return filepath


# extract audio
def extract_audio(video_path):
    output = os.path.join(OUTPUT_DIR, str(uuid.uuid4()) + ".mp3")

    subprocess.run([
        "ffmpeg",
        "-i", video_path,
        "-q:a", "0",
        "-map", "a",
        output
    ])

    return output


# generate thumbnail
def generate_thumbnail(video_path):
    output = os.path.join(OUTPUT_DIR, str(uuid.uuid4()) + ".jpg")

    subprocess.run([
        "ffmpeg",
        "-i", video_path,
        "-ss", "00:00:01",
        "-vframes", "1",
        output
    ])

    return output


@app.post("/process")
def process_media(request: MediaRequest):

    try:
        video = download_video(request.url)

        if request.operation == "audio":
            result = extract_audio(video)

        elif request.operation == "thumbnail":
            result = generate_thumbnail(video)

        else:
            return {"status": "error", "message": "Invalid operation"}

        return {
            "status": "success",
            "output": result
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }