from datetime import datetime

from pydantic import AliasChoices, BaseModel, ConfigDict, EmailStr, Field


class UserRegister(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=50,
        examples=["student_admin"],
        validation_alias=AliasChoices("username", "name", "full_name"),
    )
    email: EmailStr = Field(examples=["student@example.com"])
    password: str = Field(min_length=6, max_length=72, examples=["StrongPass@123"])


class UserPublic(BaseModel):
    id: str
    username: str
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
