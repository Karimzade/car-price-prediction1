import sys
import os

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.append(PROJECT_ROOT)

import time
import imaplib
import email
from email.utils import parseaddr
from dotenv import load_dotenv

from app1 import (
    predict_price,
    predict_customer_satisfaction
)

from user_prediction_system.prediction_storage import save_user_prediction

from web_email_LLM.email_sender_llm import (
    send_prediction_email_llm,
    send_error_email_llm
)

from web_email_LLM.llm_vehicle_extractor import extract_vehicle_data_llm

load_dotenv()


REQUIRED_FIELDS = [
    "marke",
    "modell",
    "kraftstoff",
    "getriebe",
    "hubraum_l"
]


def get_email_body(msg):
    body = ""

    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(
                part.get("Content-Disposition")
            )

            if (
                content_type == "text/plain"
                and "attachment" not in content_disposition
            ):
                body = part.get_payload(
                    decode=True
                ).decode(
                    errors="ignore"
                )
                break
    else:
        body = msg.get_payload(
            decode=True
        ).decode(
            errors="ignore"
        )

    return body


def normalize_empty_values(car_data):
    for key, value in car_data.items():
        if value == "":
            car_data[key] = None

    return car_data


def get_missing_required_fields(car_data):
    missing = []

    for field in REQUIRED_FIELDS:
        value = car_data.get(field)

        if value is None or value == "":
            missing.append(field)

        if field == "hubraum_l" and value in [0, 0.0]:
            missing.append(field)

    return list(set(missing))


def prepare_model_data(car_data):
    model_data = car_data.copy()

    model_data.setdefault("verkaufszahl", 2)
    model_data.setdefault("bundesland", "Bayern")
    model_data.setdefault("kundenzufriedenheit", 4.0)
    model_data.setdefault("jahr", 2026)
    model_data.setdefault("monat", 1)
    model_data.setdefault("wochentag", "Monday")

    if model_data.get("verkaufszahl") is None:
        model_data["verkaufszahl"] = 2

    if model_data.get("bundesland") is None:
        model_data["bundesland"] = "Bayern"

    if model_data.get("kundenzufriedenheit") is None:
        model_data["kundenzufriedenheit"] = 4.0

    if model_data.get("jahr") is None:
        model_data["jahr"] = 2026

    if model_data.get("monat") is None:
        model_data["monat"] = 1

    if model_data.get("wochentag") is None:
        model_data["wochentag"] = "Monday"

    return model_data


def read_unseen_emails_llm():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")

    mail.login(
        os.getenv("LLM_SMTP_EMAIL"),
        os.getenv("LLM_SMTP_APP_PASSWORD")
    )

    mail.select("inbox")

    result, data = mail.search(None, "UNSEEN")
    mail_ids = data[0].split()

    emails = []

    for mail_id in mail_ids:
        result, msg_data = mail.fetch(
            mail_id,
            "(RFC822)"
        )

        raw_email = msg_data[0][1]
        msg = email.message_from_bytes(raw_email)

        sender_name, sender_email = parseaddr(
            msg.get("From")
        )

        subject = msg.get(
            "Subject",
            "AutoPredict LLM Anfrage"
        )

        body = get_email_body(msg)

        emails.append({
            "name": sender_name or "Kunde",
            "email": sender_email,
            "subject": subject,
            "message": body
        })

        mail.store(
            mail_id,
            "+FLAGS",
            "\\Seen"
        )

    mail.logout()

    return emails


def process_email_llm(item):
    name = item["name"]
    user_email = item["email"]
    subject = item["subject"]
    message = item["message"]

    print("Neue LLM-E-Mail von:", user_email, flush=True)

    try:
       

        extracted_data = extract_vehicle_data_llm(message)
        extracted_data = normalize_empty_values(extracted_data)

        print("LLM EXTRACTED DATA FOR DATABASE:", extracted_data, flush=True)

        missing_fields = get_missing_required_fields(extracted_data)

        if missing_fields:
            print("Fehlende Pflichtfelder:", missing_fields, flush=True)

            send_error_email_llm(
                to_email=user_email,
                name=name,
                missing_fields=missing_fields
            )

            return

        model_data = prepare_model_data(extracted_data)

        print("LLM MODEL DATA FOR PREDICTION:", model_data, flush=True)

        predicted_price = predict_price(
            model_data
        )

        satisfaction_data = model_data.copy()
        satisfaction_data["preis_euro"] = predicted_price

        satisfaction_result = predict_customer_satisfaction(
            satisfaction_data
        )

        save_user_prediction(
            name=name,
            email=user_email,
            subject=subject,
            message=message,
            car_data=extracted_data,
            predicted_price_euro=predicted_price,
            predicted_satisfaction_label=satisfaction_result["label"],
            satisfaction_probability_percent=satisfaction_result["probability_percent"]
        )

        send_prediction_email_llm(
            to_email=user_email,
            name=name,
            price=predicted_price,
            satisfaction_label=satisfaction_result["label"],
            probability=satisfaction_result["probability_percent"]
        )

        print("LLM prediction gespeichert und Antwort gesendet.", flush=True)

    except Exception as e:
        print("LLM Worker error for email:", e, flush=True)

        send_error_email_llm(
            to_email=user_email,
            name=name
        )


def run_worker_llm():
    print("LLM Email worker started...", flush=True)

    while True:
        try:
            emails = read_unseen_emails_llm()

            for item in emails:
                process_email_llm(item)

        except Exception as e:
            print("LLM Worker loop error:", e, flush=True)

        time.sleep(10)


if __name__ == "__main__":
    run_worker_llm()