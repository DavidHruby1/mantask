import re
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
)


PASSWORD_REGEX = re.compile(r'^[A-Za-z0-9\-_:!@#$%^&*()\[\]{};<>?/\\|~\."+\',`=]+$')


class LoginInput(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, email: str) -> str:
        return email.lower()


class LoginResult(BaseModel):
    authenticated: bool


'''
class RegisterInput(BaseModel):
    email: EmailStr
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=8, max_length=128)
    password_confirmation: str = Field(..., min_length=8, max_length=128)

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, email: str) -> str:
        return email.lower()

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_person_name(cls, name: str) -> str:
        name = name.strip()
        if name == "":
            raise ValueError("First and last name cannot be empty or whitespace")
        return name

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str) -> str:
        if any(char.isspace() for char in password):
            raise ValueError("There can be no whitespace in password")
        if not PASSWORD_REGEX.fullmatch(password):
            raise ValueError("Password contains invalid characters")
        return password

    @model_validator(mode="after")
    def validate_passwords_match(self) -> Self:
        if self.password != self.password_confirmation:
            raise ValueError("Passwords do not match")
        return self


class RegisterResult(BaseModel):
    registered: bool


class ChangePasswordResult(BaseModel):
    changed: bool


class ResetPasswordResult(BaseModel):
    reset: bool
'''
