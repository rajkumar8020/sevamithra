import sys

from app.core.config import get_settings
from app.services.mailer import mask_email, send_test_message


def main(argv: list[str]) -> int:
    if len(argv) != 2 or "@" not in argv[1]:
        print("Usage: python -m app.scripts.send_test_email you@example.com")
        return 2

    recipient = argv[1].strip().lower()
    settings = get_settings()
    try:
        send_test_message(recipient, settings)
    except Exception as exc:
        print(f"FAIL: {type(exc).__name__}: {exc}")
        return 1

    print(f"PASS: Test email sent to {mask_email(recipient)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
