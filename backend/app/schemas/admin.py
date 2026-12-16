from pydantic import BaseModel, Field


class AdminLoginRequest(BaseModel):
    """Admin login credentials payload."""

    username: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=1, max_length=128)


class AdminTokenResponse(BaseModel):
    """JWT access token returned on valid admin login or initial setup."""

    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    username: str = ""


class SetupStatusResponse(BaseModel):
    """Whether initial admin account setup is required."""

    needs_setup: bool


class AdminSetupRequest(BaseModel):
    """First-time admin account creation payload."""

    username: str = Field(..., min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_.-]+$")
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=10, max_length=128)
    setup_key: str = Field(default="", max_length=128)


class ForgotPasswordRequest(BaseModel):
    """Password reset request payload."""

    email: str = Field(..., min_length=3, max_length=255)


class ResetPasswordRequest(BaseModel):
    """Password reset confirmation payload."""

    token: str = Field(..., min_length=10, max_length=256)
    new_password: str = Field(..., min_length=10, max_length=128)


class MessageResponse(BaseModel):
    """Generic status message response."""

    message: str
