from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.core import DocumentProcessor
from app.models import PersonOutput, VerificationResults, VerificationRule
from typing import List
import os

router = APIRouter(prefix="/api", tags=["verification"])

def get_processor():
    return DocumentProcessor()

@router.post("/process_person/{person_id}", response_model=PersonOutput)
async def process_person(person_id: str):
    try:
        processor = get_processor()
        return processor.process_person(person_id)
    except Exception as e:
        print(f"Error in process_person {person_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/process_all", response_model=List[PersonOutput])
async def process_all():
    out: List[PersonOutput] = []
    processor = get_processor()
    for i in range(1, 11):
        pid = f"P{i:03d}"
        try:
            out.append(processor.process_person(pid))
        except Exception as e:
            print(f"Error processing {pid}: {e}")
            out.append(PersonOutput(
                person_id=pid,
                extracted_data={},
                verification_results=VerificationResults(
                    rule_1_name_match=VerificationRule(status="FAIL"),
                    rule_2_dob_match=VerificationRule(status="FAIL"),
                    rule_3_address_match=VerificationRule(status="FAIL"),
                    rule_4_phone_match=VerificationRule(status="FAIL"),
                    rule_5_father_name_match=VerificationRule(status="FAIL"),
                    rule_6_pan_format=VerificationRule(status="FAIL"),
                    rule_7_aadhaar_format=VerificationRule(status="FAIL"),
                ),
                overall_status="FAILED"
            ))
    return out

@router.get("/ocr_dump/{person_id}/{doc_stub}")
async def get_ocr_dump(person_id: str, doc_stub: str):
    path = os.path.join("data_ocr", person_id, f"{doc_stub}.txt")
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Dump not found")
    return FileResponse(path, media_type="text/plain", filename=f"{doc_stub}.txt")

@router.get("/ocr_dump_list/{person_id}")
async def list_ocr_dumps(person_id: str):
    base = os.path.join("data_ocr", person_id)
    if not os.path.isdir(base):
        return []
    out = []
    for name in os.listdir(base):
        if name.lower().endswith(".txt"):
            out.append({"name": name, "url": f"/api/ocr_dump/{person_id}/{os.path.splitext(name)[0]}"})
    return out