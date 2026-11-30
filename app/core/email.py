import smtplib
from email.message import EmailMessage
from app.core.config import settings


def send_password_reset_email(to_email: str, raw_token: str) -> None:
    reset_url = f"{settings.BACKEND_BASE_URL}/users/reset-password?token={raw_token}"

    msg = EmailMessage()
    msg["Subject"] = "بازیابی رمز عبور"
    msg["From"] = settings.SMTP_FROM_EMAIL or settings.SMTP_USER
    msg["To"] = to_email

    msg.set_content(
        f"درخواست بازیابی رمز عبور برای حساب شما ثبت شد.\n\n"
        # f"توکن بازیابی:\n{raw_token}\n\n"
        f"لینک مرجع:\n{reset_url}\n\n"
        f"این توکن تا {settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} دقیقه معتبر است.\n"
        f"اگر شما این درخواست را نداده‌اید، این ایمیل را نادیده بگیرید."
    )

    if not settings.SMTP_HOST or not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        print(f"[DEV EMAIL -> {to_email}] token={raw_token} | url={reset_url}")
        return

    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as server:
        if settings.SMTP_USE_TLS:
            server.starttls()
        server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        server.send_message(msg)