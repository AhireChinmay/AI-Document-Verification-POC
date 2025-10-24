from typing import Dict, Optional
import re
from datetime import datetime
from app.models import VerificationRule, ExtractedEntity, VerificationResults, DocumentData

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

    def apply_rules(self, docs: Dict[str, DocumentData]) -> VerificationResults:
        entities = [d.extracted for d in docs.values() if d and d.extracted]
        if not entities:
            fail = VerificationRule(status="FAIL")
            return VerificationResults(
                rule_1_name_match=fail, rule_2_dob_match=fail, rule_3_address_match=fail,
                rule_4_phone_match=fail, rule_5_father_name_match=fail,
                rule_6_pan_format=fail, rule_7_aadhaar_format=fail
            )

        names = [self.normalize_name(e.full_name) for e in entities if e.full_name]
        rule_1 = VerificationRule(status="PASS" if names and len(set(names)) <= 1 else "FAIL")

        dobs = [self.normalize_dob(e.date_of_birth) for e in entities if e.date_of_birth]
        dobs = [d for d in dobs if d]
        rule_2 = VerificationRule(status="PASS" if dobs and len(set(dobs)) <= 1 else "FAIL")

        pincodes = []
        for e in entities:
            comp = self.parse_address_components(e.address)
            if comp.get('pincode'):
                pincodes.append(comp['pincode'])
        rule_3 = VerificationRule(status="PASS" if pincodes and len(set(pincodes)) <= 1 else "FAIL")

        phones = [self.normalize_phone(e.phone_number) for e in entities if e.phone_number]
        phones = [p for p in phones if p]
        rule_4 = VerificationRule(status="PASS" if phones and len(set(phones)) <= 1 else "FAIL")

        fnames = [self.normalize_name(e.fathers_name) for e in entities if e.fathers_name]
        rule_5 = VerificationRule(status="PASS" if fnames and len(set(fnames)) <= 1 else "FAIL")

        pans = [e.pan for e in entities if e.pan]
        rule_6 = VerificationRule(status="PASS" if any(self.validate_pan(p) for p in pans) else "FAIL")

        aads = [e.aadhaar for e in entities if e.aadhaar]
        rule_7 = VerificationRule(status="PASS" if any(self.validate_aadhaar(a) for a in aads) else "FAIL")

        return VerificationResults(
            rule_1_name_match=rule_1,
            rule_2_dob_match=rule_2,
            rule_3_address_match=rule_3,
            rule_4_phone_match=rule_4,
            rule_5_father_name_match=rule_5,
            rule_6_pan_format=rule_6,
            rule_7_aadhaar_format=rule_7,
        )
