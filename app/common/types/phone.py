from typing import Annotated

from pydantic_extra_types.phone_numbers import PhoneNumberValidator

from config import settings

PhoneNumberE164 = Annotated[
    str,
    PhoneNumberValidator(number_format="E164", default_region=settings.default_region),
]
