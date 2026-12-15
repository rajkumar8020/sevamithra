from pydantic import BaseModel, Field


class AdminLoginRequest(BaseModel):
    """Admin login credentials payload."""

    username: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=1, max_length=128)


class AdminTokenResponse(BaseModel):
    """JWT access token returned on valid admin login."""

    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
