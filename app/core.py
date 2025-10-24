from app.services.ocr_service import OCRService
from app.services.llm_service import LLMService
from app.services.validation_service import ValidationService
from app.models import DocumentData, ExtractedEntity, DocumentType, PersonOutput
import os

def _ensure_dir(path: str):
    os.makedirs(path, exist_ok=True)

class DocumentProcessor:
    def __init__(self):
        self.ocr = OCRService()
        self.llm = LLMService()
        self.validator = ValidationService()

    def _candidate_paths(self, base_dir: str, person_id: str, basename: str):
        return [
            os.path.join(base_dir, person_id, f"{person_id}_{basename}.png"),
            os.path.join(base_dir, person_id, f"{person_id}_{basename}.jpg"),
            os.path.join(base_dir, person_id, f"{person_id}_{basename}.jpeg"),
        ]

    def _resolve_file(self, base_dir: str, person_id: str, basename: str) -> str | None:
        for p in self._candidate_paths(base_dir, person_id, basename):
            if os.path.exists(p):
                return p
        return None

    def process_person(self, person_id: str, data_dir: str = "data") -> PersonOutput:
        person_dir = os.path.join(data_dir, person_id)
        if not os.path.isdir(person_dir):
            raise FileNotFoundError(f"Person directory not found: {person_dir}")

        mapping = {
            DocumentType.GOVERNMENT_ID: "government_id",
            DocumentType.BANK_STATEMENT: "bank_statement",
            DocumentType.EMPLOYMENT_LETTER: "employment_letter",
        }

        docs: dict[str, DocumentData] = {}
        dump_dir = os.path.join("data_ocr", person_id)
        _ensure_dir(dump_dir)

        for doc_type, basename in mapping.items():
            img_path = self._resolve_file(data_dir, person_id, basename)
            if not img_path:
                print(f"Warning: Missing {basename} for {person_id}; skipping")
                continue

            # OCR
            ocr_text = self.ocr.extract_text(img_path)

            # Dump raw OCR for review
            doc_stub = os.path.splitext(os.path.basename(img_path))[0]
            dump_path = os.path.join(dump_dir, f"{doc_stub}.txt")
            try:
                with open(dump_path, "w", encoding="utf-8") as f:
                    f.write(ocr_text or "")
            except Exception as _e:
                print(f"Warning: could not write OCR dump {dump_path}: {_e}")

            # LLM extraction
            entities = self.llm.structure_entities(ocr_text)
            extracted = ExtractedEntity(**{k: (v if v is not None else None) for k, v in entities.items()})
            key = basename  # stable key names
            docs[key] = DocumentData(type=doc_type, extracted=extracted)

        if not docs:
            raise ValueError(f"No documents found for {person_id}")

        verif_results = self.validator.apply_rules(docs)
        rule_statuses = [
            verif_results.rule_1_name_match.status,
            verif_results.rule_2_dob_match.status,
            verif_results.rule_3_address_match.status,
            verif_results.rule_4_phone_match.status,
            verif_results.rule_5_father_name_match.status,
            verif_results.rule_6_pan_format.status,
            verif_results.rule_7_aadhaar_format.status,
        ]
        overall = "VERIFIED" if all(s == "PASS" for s in rule_statuses) else "FAILED"

        return PersonOutput(
            person_id=person_id,
            extracted_data=docs,
            verification_results=verif_results,
            overall_status=overall,
        )
