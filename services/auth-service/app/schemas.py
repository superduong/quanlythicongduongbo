from uuid import UUID

from pydantic import BaseModel, EmailStr, Field

from rcpm_common.auth import UserRole


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str
    phone: str | None = None
    role: UserRole = UserRole.VIEWER


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    id: UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool

    @classmethod
    def model_validate(cls, obj, **kwargs):
        data = {
            "id": obj.id,
            "email": obj.email,
            "full_name": obj.full_name,
            "role": obj.role.value if hasattr(obj.role, "value") else obj.role,
            "is_active": obj.is_active,
        }
        return cls(**data)
