from datetime import datetime
import re
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.models.roles import UserRole, VALID_ROLES

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


class ProfileFields(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    full_name: str | None = Field(default=None, min_length=1, max_length=120)
    mobile: str | None = Field(default=None, pattern=r"^\+?[0-9]{7,15}$")
    city: str | None = Field(default=None, min_length=1, max_length=100)
    locality: str | None = Field(default=None, min_length=1, max_length=120)
    preferred_language: Literal["en", "hi", "hinglish", "as", "bn", "gu", "kn", "ml", "mr", "ne", "or", "pa", "ta", "te", "ur", "brx", "doi", "ks", "gom", "mai", "mni", "sa", "sat", "sd"] | None = None


class UserRegisterRequest(ProfileFields):
    model_config = ConfigDict(str_strip_whitespace=False)

    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    role: Optional[str] = None

    @field_validator("email")
    @classmethod
    def validate_and_normalize_email(cls, v: str) -> str:
        clean = v.strip().lower()
        if not EMAIL_REGEX.match(clean):
            raise ValueError("Invalid email format.")
        return clean

    @field_validator("password")
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if len(v.strip()) < 8:
            raise ValueError("Password must be at least 8 non-empty characters.")
        if len(v.encode("utf-8")) > 72:
            raise ValueError("Password must be at most 72 UTF-8 bytes.")
        return v

    @field_validator("role")
    @classmethod
    def validate_optional_role(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            clean = v.strip().lower()
            if clean not in VALID_ROLES:
                raise ValueError("Invalid role.")
            return clean
        return v


class UserLoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=1, max_length=128)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class ProfileUpdateRequest(ProfileFields):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=72)

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        return UserRegisterRequest.validate_password_strength(value)


class UserResponse(ProfileFields):
    user_id: str
    email: str
    role: str = UserRole.CITIZEN.value
    created_at: datetime
    is_active: bool = True


class AuthResponse(BaseModel):
    user: UserResponse
