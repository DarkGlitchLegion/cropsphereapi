from typing import Literal

from pydantic import Field

from schemas.base import SchemaBase


class LoginRequest(SchemaBase):
    email: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=1, max_length=128)


class TokenRead(SchemaBase):
    access_token: str
    token_type: Literal["bearer"]