import re
from typing import Optional

def validate_phone(phone: Optional[str]) -> bool:
    if not phone:
        return True
    # Strip spaces, dashes, +91
    cleaned = re.sub(r"[\s\-\(\)\+]", "", phone)
    if cleaned.startswith("91") and len(cleaned) == 12:
        cleaned = cleaned[2:]
    return len(cleaned) == 10 and cleaned.isdigit()

def validate_pin_code(pin: Optional[str]) -> bool:
    if not pin:
        return False
    cleaned = pin.strip()
    return len(cleaned) == 6 and cleaned.isdigit()

def validate_registration_no(reg_no: Optional[str]) -> bool:
    if not reg_no:
        return False
    # Format e.g. ASM-TOUR-2024-GLG-0001 or ASM-GUIDE-2024-GLG-0001
    return bool(re.match(r"^ASM-(TOUR|GUIDE)-\d{4}-[A-Z0-9]{2,5}-\d{3,5}$", reg_no.strip().upper()))
