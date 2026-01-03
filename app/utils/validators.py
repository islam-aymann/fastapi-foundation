from pydantic import EmailStr, TypeAdapter

from app.types import PhoneNumberE164

EMAIL_ADAPTER = TypeAdapter(EmailStr)
PHONE_ADAPTER = TypeAdapter(PhoneNumberE164)
