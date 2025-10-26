from pydantic import BaseModel
from typing import Dict, Optional
from enum import Enum

class DocumentType(str, Enum):
    GOVERNMENT_ID = "government_id"
    BANK_STATEMENT = "bank_statement"
    EMPLOYMENT_LETTER = "employment_letter"

class ExtractedEntity(BaseModel):
    full_name: Optional[str] = None
    fathers_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    address: Optional[str] = None
    phone_number: Optional[str] = None
    email: Optional[str] = None
    aadhaar: Optional[str] = None
    pan: Optional[str] = None
    employee_id: Optional[str] = None
    account_number: Optional[str] = None
    designation: Optional[str] = None  # added for employment letter

class DocumentData(BaseModel):
    type: DocumentType
    extracted: ExtractedEntity

class VerificationRule(BaseModel):
    status: str  # "PASS" or "FAIL"

class VerificationResults(BaseModel):
    rule_1_name_match: VerificationRule
    rule_2_dob_match: VerificationRule
    rule_3_address_match: VerificationRule
    rule_4_phone_match: VerificationRule
    rule_5_father_name_match: VerificationRule
    rule_6_pan_format: VerificationRule
    rule_7_aadhaar_format: VerificationRule

class PersonOutput(BaseModel):
    person_id: str
    extracted_data: Dict[str, DocumentData]
    verification_results: VerificationResults
    overall_status: str
