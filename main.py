from fastapi import FastAPI
from pydantic import BaseModel
from rapidfuzz import process, fuzz
import dns.resolver

app = FastAPI()

class EmailPayload(BaseModel):
    email: str
    customer_id: str | None = None

VALID_DOMAINS = [
    "gmail.com",
    "hotmail.com",
    "outlook.com",
    "yahoo.com",
    "icloud.com",
    "live.com",
    "me.com"
]

def has_mx(domain: str) -> bool:
    try:
        dns.resolver.resolve(domain, "MX")
        return True
    except:
        return False

@app.post("/fix-email")
def fix_email(data: EmailPayload):
    email = data.email.lower()

    if "@" not in email:
        return {"status": "unfixable"}

    local, domain = email.split("@")

    match, score, _ = process.extractOne(
        domain,
        VALID_DOMAINS,
        scorer=fuzz.ratio
    )

    if score >= 88 and has_mx(match):
        return {
            "status": "correctable",
            "corrected_email": f"{local}@{match}",
            "confidence": score
        }

    return {
        "status": "needs_confirmation",
        "suggested_domain": match,
        "confidence": score
    }
