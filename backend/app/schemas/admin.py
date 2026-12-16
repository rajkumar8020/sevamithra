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

    username: str = Field(..., min_length=4, max_length=20, pattern=r"^[a-zA-Z0-9_]+$")
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=10, max_length=128)
    setup_key: str = Field(default="", max_length=128)


class ForgotPasswordRequest(BaseModel):
    """Password reset request payload."""

    email: str = Field(..., min_length=1, max_length=255)


class ForgotPasswordResponse(BaseModel):
    """Password reset response with optional masked email and dev delivery hint."""

    message: str
    masked_email: str | None = None
    delivery: str | None = None


class ResetPasswordRequest(BaseModel):
    """Password reset confirmation payload."""

    token: str = Field(..., min_length=10, max_length=256)
    new_password: str = Field(..., min_length=10, max_length=128)


class AccountEmailUpdateRequest(BaseModel):
    """Authenticated admin email update payload."""

    current_password: str = Field(..., min_length=1, max_length=128)
    new_email: str = Field(..., min_length=1, max_length=255)


class AccountInfoResponse(BaseModel):
    """Current signed-in administrator profile summary."""

    username: str
    email: str | None = None


class MessageResponse(BaseModel):
    """Generic status message response."""

    message: str
