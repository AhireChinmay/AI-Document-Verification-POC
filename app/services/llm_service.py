from openai import OpenAI
from dotenv import load_dotenv
import os
import json

load_dotenv()

class LLMService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set in .env")
        self.client = OpenAI(api_key=api_key)

    def structure_entities(self, ocr_text: str) -> dict:
        if not ocr_text or not ocr_text.strip():
            print("No OCR text; returning empty entities")
            return {}

        system_msg = (
            "You are a strict JSON extractor. Respond with JSON only (no code fences, "
            "no markdown, no prose). If a field is missing, use null."
        )
        user_prompt = (
            "You will receive OCR text from one of: government_id, bank_statement, employment_letter.\n"
            "Map synonyms into these exact JSON keys and return JSON only:\n"
            "{\n"
            '  "full_name": "string or null",\n'
            '  "fathers_name": "string or null",\n'
            '  "date_of_birth": "YYYY-MM-DD or null",\n'
            '  "address": "string or null",\n'
            '  "phone_number": "+91XXXXXXXXXX or null",\n'
            '  "email": "string or null",\n'
            '  "aadhaar": "12 digits or null",\n'
            '  "pan": "AAAAA9999A or null",\n'
            '  "employee_id": "string or null",\n'
            '  "account_number": "string or null",\n'
            '  "designation": "string or null"\n'
            "}\n"
            "Synonym mapping rules:\n"
            "- Bank statement: name_of_account_holder -> full_name; account_number -> account_number; date_of_birth -> date_of_birth; phone_number -> phone_number; address -> address.\n"
            "- Employment letter: name_of_employee -> full_name; fathers_name -> fathers_name; Date_of_birth -> date_of_birth; Employee_id -> employee_id; designation -> designation; PAN_number -> pan; email -> email; address -> address.\n"
            "- Government ID: name -> full_name; fathers_name -> fathers_name; date_of_birth -> date_of_birth; Aadhar_number/Aadhaar -> aadhaar; address -> address; phone_number -> phone_number.\n"
            "Normalize DOB to YYYY-MM-DD, Indian phone to +91, fix common OCR confusions (o/0, l/1, S/5, B/8), and set missing fields to null.\n"
            "Text:\n" + ocr_text[:4000]
        )

        try:
            resp = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_msg},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.0,
                max_tokens=500,
            )
            content = (resp.choices[0].message.content or "").strip()
            # Remove common wrappers if any slipped through
            for token in ("``````", "`"):
                if token in content:
                    content = content.replace(token, "")
            content = content.strip()

            data = json.loads(content)
            if not isinstance(data, dict):
                return {}
            return data
        except Exception as e:
            print(f"LLM extraction error: {e}; returning empty entities")
            return {}
