# user.py 
from pydantic import BaseModel, Field, EmailStr, validator


class Token(BaseModel):
    access_token: str
    token_type: str


class UserBase(BaseModel):
    username: str
    first_name: str
    last_name: str
    email: EmailStr
    password: str
    password_confirmation: str

class UserLogin(BaseModel):
    username: str
    password: str



class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=8)
    password_confirmation: str = Field(..., min_length=6, max_length=8)

    @validator("password_confirmation")
    def passwords_match(cls, v, values):
        if "password" in values and v != values["password"]:
            raise ValueError("Passwords do not match")
        return v


class User(UserBase):
    id: int

    class Config:
        orm_mode = True


class UserInDB(User):
    hashed_password: str
