from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional
from datetime import datetime


# -------- Base Schema --------
class EmployeeBase(BaseModel):
    name: str
    email: EmailStr
    department: Optional[str] = None
    role: Optional[str] = None

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Name cannot be empty or whitespace-only')
        return v.strip()


# -------- Create Request --------
class EmployeeCreate(EmployeeBase):
    pass


# -------- Update Request --------
class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None
    role: Optional[str] = None

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if v is not None:
            if not v or not v.strip():
                raise ValueError('Name cannot be empty or whitespace-only')
            return v.strip()
        return v


# -------- Response Schema --------
class EmployeeResponse(EmployeeBase):
    id: int
    date_joined: datetime

    class ConfigDict:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
