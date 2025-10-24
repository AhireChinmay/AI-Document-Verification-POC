import os
import base64
import requests
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

VISION_API_URL = "https://vision.googleapis.com/v1/images:annotate"

class OCRService:
    def __init__(self):
        self.api_key = os.getenv("VISION_API_KEY")
        if not self.api_key:
            raise ValueError("VISION_API_KEY not set in .env")

    def extract_text(self, image_path: str) -> str:
        if not os.path.exists(image_path):
            print(f"Warning: Image not found at {image_path}")
            return ""

        # Optional light check
        try:
            with Image.open(image_path) as _img:
                pass
        except Exception as e:
            print(f"Image open error for {image_path}: {e}")
            return ""

        try:
            with open(image_path, "rb") as f:
                image_b64 = base64.b64encode(f.read()).decode("utf-8")
        except Exception as e:
            print(f"Read error for {image_path}: {e}")
            return ""

        payload = {
            "requests": [
                {
                    "image": {"content": image_b64},
                    "features": [{"type": "TEXT_DETECTION", "maxResults": 1}],
                }
            ]
        }
        params = {"key": self.api_key}
        try:
            resp = requests.post(VISION_API_URL, json=payload, params=params, timeout=30)
        except Exception as e:
            print(f"Vision API request error for {image_path}: {e}")
            return ""

        if resp.status_code != 200:
            print(f"Vision API error {resp.status_code} for {image_path}: {resp.text[:200]}")
            return ""

        data = resp.json()
        annotations = (data.get("responses") or [{}])[0].get("textAnnotations") or []
        text = annotations[0]["description"] if annotations else ""
        print(f"OCR success for {image_path}: {len(text)} chars extracted")
        return text
