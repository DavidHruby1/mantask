import re

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    field_validator,
)


PASSWORD_REGEX = re.compile(r'^[A-Za-z0-9\-_:!@#$%^&*()\[\]{};<>?/\\|~\."+\',`=]+$')
NAME_REGEX = re.compile(r"^[\w\-:,. ]+$")


class BootstrapSetup(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    organization_name: str = Field(..., min_length=1, max_length=100)
    team_name: str = Field(..., min_length=1, max_length=100)
    bootstrap_secret: str = Field(..., min_length=32, max_length=256)

    @field_validator("first_name", "last_name")
    @classmethod
    def validate_person_name(cls, name: str) -> str:
        name = name.strip()
        if name == "":
            raise ValueError("First and last name cannot be empty or whitespace")
        return name

    @field_validator("email")
    @classmethod
    def lowercase_email(cls, email: str) -> str:
        return email.lower()

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str) -> str:
        if any(char.isspace() for char in password):
            raise ValueError("There can be no whitespace in password")
        if not PASSWORD_REGEX.fullmatch(password):
            raise ValueError("Password contains invalid characters")
        return password

    @field_validator("organization_name", "team_name")
    @classmethod
    def validate_names(cls, name: str) -> str:
        name = name.strip()
        if name == "":
            raise ValueError("Organization and team names cannot be empty or whitespace")
        if not NAME_REGEX.fullmatch(name):
            raise ValueError("Organization and team names can only contain letters, numbers, spaces and -_:")
        return name


class BootstrapResult(BaseModel):
    bootstrapped: bool


class BootstrapStatus(BaseModel):
    bootstrapped: bool
