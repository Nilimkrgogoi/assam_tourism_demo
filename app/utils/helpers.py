import random
import string
from datetime import datetime

def generate_booking_ref() -> str:
    now_str = datetime.now().strftime("%Y%m")
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=5))
    return f"BK-{now_str}-{suffix}"

def generate_grievance_no(district_code: str = "GLG") -> str:
    now_str = datetime.now().strftime("%Y%m")
    code_upper = district_code[:3].upper() if district_code else "ASM"
    suffix = "".join(random.choices(string.digits, k=4))
    return f"GRV-{now_str}-{code_upper}-{suffix}"

def generate_property_reg_no(district_code: str = "GLG") -> str:
    year = datetime.now().year
    code_upper = district_code[:4].upper() if district_code else "ASM"
    seq = random.randint(100, 9999)
    return f"ASM-TOUR-{year}-{code_upper}-{seq:04d}"

def generate_guide_reg_no(district_code: str = "GLG") -> str:
    year = datetime.now().year
    code_upper = district_code[:4].upper() if district_code else "ASM"
    seq = random.randint(10, 999)
    return f"ASM-GUIDE-{year}-{code_upper}-{seq:03d}"

def format_inr(amount: int) -> str:
    return f"₹ {amount:,}"
