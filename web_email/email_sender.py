import smtplib
from email.message import EmailMessage
import os
from dotenv import load_dotenv

load_dotenv()


def send_prediction_email(
    to_email,
    name,
    price,
    satisfaction_label,
    probability
):
    sender_email = os.getenv("SMTP_EMAIL")
    sender_password = os.getenv("SMTP_APP_PASSWORD")

    msg = EmailMessage()
    msg["Subject"] = "Ihre AutoPredict AI Prognose"
    msg["From"] = sender_email
    msg["To"] = to_email

    msg.set_content(f"""
Hallo {name},

vielen Dank für Ihre E-Mail.

Ihre KI-Prognose wurde erfolgreich erstellt.

Geschätzter Preis: {price:,.2f} €

Vorhergesagte Kundenzufriedenheit: {satisfaction_label}

Wahrscheinlichkeit für zufrieden: {probability}%

Mit freundlichen Grüßen
AutoPredict AI
Klassisches E-Mail-System
""")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, sender_password)
        smtp.send_message(msg)


def send_error_email(to_email, name, missing_fields=None):
    sender_email = os.getenv("SMTP_EMAIL")
    sender_password = os.getenv("SMTP_APP_PASSWORD")

    missing_text = ""
    if missing_fields:
        missing_text = "\nFehlende Pflichtangaben:\n" + "\n".join(
            [f"- {field}" for field in missing_fields]
        )

    msg = EmailMessage()
    msg["Subject"] = "AutoPredict AI - Fehlende Fahrzeugdaten"
    msg["From"] = sender_email
    msg["To"] = to_email

    msg.set_content(f"""
Hallo {name},

leider konnte die KI keine zuverlässige Prognose erstellen.

Für die Prognose müssen mindestens diese 5 Fahrzeugdaten vorhanden sein:

- Marke
- Modell
- Kraftstoff
- Getriebe
- Hubraum
{missing_text}

Beispiel:

Ich möchte eine Prognose für einen Audi A4 mit Benzin,
Automatikgetriebe und 2.0 Liter Hubraum erhalten.

Mit freundlichen Grüßen
AutoPredict AI
Klassisches E-Mail-System
""")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender_email, sender_password)
        smtp.send_message(msg)