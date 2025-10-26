from typing import Dict, Optional
import re
from datetime import datetime
from app.models import VerificationRule, ExtractedEntity, VerificationResults, DocumentData, DocumentType

class ValidationService:
    @staticmethod
    def normalize_name(name: Optional[str]) -> str:
        name = name or ""
        return " ".join(name.lower().strip().split())

    @staticmethod
    def normalize_dob(dob: Optional[str]) -> Optional[str]:
        if not dob:
            return None
        for fmt in ['%d/%m/%Y', '%d-%m-%Y', '%B %d, %Y', '%Y-%m-%d', '%d %m %Y']:
            try:
                return datetime.strptime(dob, fmt).strftime('%Y-%m-%d')
            except ValueError:
                continue
        return None

    @staticmethod
    def normalize_phone(phone: Optional[str]) -> str:
        phone = re.sub(r'[^\d+]', '', (phone or ''))
        if phone.startswith('+91') and len(phone) == 13:
            return phone
        if phone.startswith('91') and len(phone) == 12:
            return '+' + phone
        if len(phone) == 10 and phone.isdigit():
            return '+91' + phone
        return phone

    @staticmethod
    def parse_address_components(addr: Optional[str]) -> Dict[str, str]:
        text = addr or ''
        pin = re.search(r'\b\d{6}\b', text)
        return {'pincode': pin.group(0) if pin else ''}

    @staticmethod
    def validate_pan(pan: Optional[str]) -> bool:
        if not pan:
            return False
        return bool(re.fullmatch(r'[A-Z]{5}\d{4}[A-Z]', pan.upper()))

    @staticmethod
    def validate_aadhaar(aadhaar: Optional[str]) -> bool:
        if not aadhaar:
            return False
        return bool(re.fullmatch(r'\d{12}', aadhaar))

# this is rules
    def _collect(self, docs: Dict[str, DocumentData], doc_type: DocumentType) -> Optional[ExtractedEntity]:
        for k, v in docs.items():
            if v and v.type == doc_type:
                return v.extracted
        return None

    def apply_rules(self, docs: Dict[str, DocumentData]) -> VerificationResults:
        gov = self._collect(docs, DocumentType.GOVERNMENT_ID)
        bank = self._collect(docs, DocumentType.BANK_STATEMENT)
        empl = self._collect(docs, DocumentType.EMPLOYMENT_LETTER)

        # R1: Name match across all three (need at least 2 present)
        names = []
        for e in (gov, bank, empl):
            if e and e.full_name:
                names.append(self.normalize_name(e.full_name))
        rule_1 = VerificationRule(
            status="PASS" if len(names) >= 2 and len(set(names)) == 1 else "FAIL"
        )

        # R2: DOB match across all three (need at least 2 present)
        dobs = []
        for e in (gov, bank, empl):
            if e and e.date_of_birth:
                nd = self.normalize_dob(e.date_of_birth)
                if nd:
                    dobs.append(nd)
        rule_2 = VerificationRule(
            status="PASS" if len(dobs) >= 2 and len(set(dobs)) == 1 else "FAIL"
        )

        # R3: Address match by pincode across all three (need at least 2 present)
        pins = []
        for e in (gov, bank, empl):
            if e and e.address:
                comp = self.parse_address_components(e.address)
                if comp.get("pincode"):
                    pins.append(comp["pincode"])
        rule_3 = VerificationRule(
            status="PASS" if len(pins) >= 2 and len(set(pins)) == 1 else "FAIL"
        )

        # R4: Phone match only between government_id and bank_statement
        phone_vals = []
        for e in (gov, bank):  # employment letter excluded by spec
            if e and e.phone_number:
                phone_vals.append(self.normalize_phone(e.phone_number))
        # Need both present and equal
        rule_4 = VerificationRule(
            status="PASS" if len(phone_vals) == 2 and len(set(phone_vals)) == 1 else "FAIL"
        )

        # R5: Father's name match only between government_id and employment_letter
        father_vals = []
        for e in (gov, empl):  # bank statement excluded by spec
            if e and e.fathers_name:
                father_vals.append(self.normalize_name(e.fathers_name))
        rule_5 = VerificationRule(
            status="PASS" if len(father_vals) == 2 and len(set(father_vals)) == 1 else "FAIL"
        )

        # R6: PAN format must be valid if present in employment_letter only
        pan_ok = False
        if empl and empl.pan:
            pan_ok = self.validate_pan(empl.pan)
        rule_6 = VerificationRule(status="PASS" if pan_ok else "FAIL")

        # R7: Aadhaar format must be valid if present in government_id only
        aadhaar_ok = False
        if gov and gov.aadhaar:
            aadhaar_ok = self.validate_aadhaar(gov.aadhaar)
        rule_7 = VerificationRule(status="PASS" if aadhaar_ok else "FAIL")

        return VerificationResults(
            rule_1_name_match=rule_1,
            rule_2_dob_match=rule_2,
            rule_3_address_match=rule_3,
            rule_4_phone_match=rule_4,
            rule_5_father_name_match=rule_5,
            rule_6_pan_format=rule_6,
            rule_7_aadhaar_format=rule_7,
        )
