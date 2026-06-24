import smtplib
from email.message import EmailMessage
import os
from dotenv import load_dotenv

load_dotenv()


def send_prediction_email_llm(
    to_email,
    name,
    price,
    satisfaction_label,
    probability
):
    sender_email = os.getenv("LLM_SMTP_EMAIL")
    sender_password = os.getenv("LLM_SMTP_APP_PASSWORD")

    msg = EmailMessage()
    msg["Subject"] = "Ihre AutoPredict AI LLM-Prognose"
    msg["From"] = sender_email
    msg["To"] = to_email

    msg.set_content(f"""
Hallo {name},

vielen Dank für Ihre E-Mail.

Ihre intelligente LLM-gestützte KI-Prognose wurde erfolgreich erstellt.

Geschätzter Preis: {price:,.2f} €

Vorhergesagte Kundenzufriedenheit: {satisfaction_label}

Wahrscheinlichkeit für zufrieden: {probability}%

Mit freundlichen Grüßen
AutoPredict AI
LLM-System
""")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, sender_password)
        smtp.send_message(msg)


def send_error_email_llm(to_email, name, missing_fields=None):
    sender_email = os.getenv("LLM_SMTP_EMAIL")
    sender_password = os.getenv("LLM_SMTP_APP_PASSWORD")

    missing_text = ""
    if missing_fields:
        missing_text = "\nFehlende Pflichtangaben:\n" + "\n".join(
            [f"- {field}" for field in missing_fields]
        )

    msg = EmailMessage()
    msg["Subject"] = "AutoPredict AI LLM - Fehlende Fahrzeugdaten"
    msg["From"] = sender_email
    msg["To"] = to_email

    msg.set_content(f"""
Hallo {name},

leider konnte das LLM-System keine zuverlässige Prognose erstellen.

Für die Prognose müssen mindestens diese 5 Fahrzeugdaten vorhanden sein:

- Marke
- Modell
- Kraftstoff
- Getriebe
- Hubraum
{missing_text}

Beispiel:

Ich fahre einen A4 von Audi. Es ist kein Diesel und auch kein Elektroauto,
sondern ein normaler Verbrenner mit Ottomotor. Die Schaltung ist nicht manuell,
sie wechselt die Gänge selbst. Der Motor hat ungefähr zwei Liter.

Mit freundlichen Grüßen
AutoPredict AI
LLM-System
""")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, sender_password)
        smtp.send_message(msg)