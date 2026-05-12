import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings


def send_email(to_email: str, subject: str, html_body: str) -> bool:
    if not settings.SMTP_USER or not settings.SMTP_PASSWORD:
        print(f"[DEV] Email to {to_email}: {subject}")
        return False

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{settings.EMAILS_FROM_NAME} <{settings.EMAILS_FROM_EMAIL}>"
        msg["To"] = to_email
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.EMAILS_FROM_EMAIL, to_email, msg.as_string())

        return True
    except Exception as e:
        print(f"Email send error: {e}")
        return False


def send_apply_status_email(user_email: str, user_name: str, vacancy_title: str, status: str):
    status_map = {
        "pending": "Ko'rib chiqilmoqda",
        "reviewed": "Ko'rib chiqildi",
        "interview": "Intervyuga taklif qilindingiz! 🎉",
        "accepted": "Qabul qilindingiz! ✅",
        "rejected": "Arizangiz rad etildi",
    }
    html = f"""
    <html><body>
    <h2>Jobify — Ariza holati</h2>
    <p>Salom, <strong>{user_name}</strong>!</p>
    <p><strong>{vacancy_title}</strong> vakansiyasidagi arizangiz holati yangilandi:</p>
    <h3 style="color:#2563eb">{status_map.get(status, status)}</h3>
    <p>Batafsil ma'lumot uchun <a href="#">Jobify</a> platformasiga kiring.</p>
    </body></html>
    """
    send_email(user_email, f"Ariza holati: {vacancy_title}", html)


def send_welcome_email(user_email: str, user_name: str):
    html = f"""
    <html><body>
    <h2>Jobify'ga xush kelibsiz! 🎉</h2>
    <p>Salom, <strong>{user_name}</strong>!</p>
    <p>Ro'yxatdan o'tganingiz uchun rahmat. Endi siz vakansiyalar qidirish va ariza topshirishingiz mumkin.</p>
    </body></html>
    """
    send_email(user_email, "Jobify'ga xush kelibsiz!", html)
