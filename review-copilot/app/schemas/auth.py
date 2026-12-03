import re
from datetime import datetime

from pydantic import BaseModel, ConfigDict, ValidationError, field_validator

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PASSWORD_MIN = 8
PASSWORD_MAX = 128  # argon2 hashing-e DoS thekate upper limit


def _clean_email(value: str) -> str:
    value = value.strip().lower()
    if len(value) > 255 or not EMAIL_RE.match(value):
        raise ValueError("Email ta thik na")
    return value


class RegisterIn(BaseModel):
    email: str
    password: str
    name: str = ""

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _clean_email(value)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        if len(value) < PASSWORD_MIN:
            raise ValueError(f"Password kom pokkhe {PASSWORD_MIN} character hote hobe")
        if len(value) > PASSWORD_MAX:
            raise ValueError(f"Password onek boro (max {PASSWORD_MAX} character)")
        return value

    @field_validator("name")
    @classmethod
    def check_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) > 120:
            raise ValueError("Naam onek boro (max 120 character)")
        return value


class LoginIn(BaseModel):
    email: str
    password: str

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        return _clean_email(value)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        if not value:
            raise ValueError("Password dao")
        if len(value) > PASSWORD_MAX:
            raise ValueError("Password thik na")
        return value


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    plan: str
    plan_expires_at: datetime | None = None


def first_error(exc: ValidationError) -> str:
    """Form page-e dekhanor jonno prothom validation message."""
    msg = exc.errors()[0]["msg"]
    return msg.removeprefix("Value error, ")
