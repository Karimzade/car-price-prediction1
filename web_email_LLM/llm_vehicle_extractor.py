from groq import Groq
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def extract_json_from_text(text):
    match = re.search(r"\{.*\}", text, re.DOTALL)

    if not match:
        print("RAW LLM RESPONSE:")
        print(text)
        raise ValueError("No JSON object found in LLM response")

    return match.group(0)


def is_vehicle_request(message):
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": """
You classify German emails.

Decide if the email is a real customer request for a vehicle price or customer satisfaction prediction.

Return ONLY JSON:
{
  "is_vehicle_request": true
}

or

{
  "is_vehicle_request": false
}

Return false for Google emails, account emails, newsletters, spam, confirmations, or unrelated messages.
No explanation.
No markdown.
"""
            },
            {
                "role": "user",
                "content": message
            }
        ]
    )

    raw_result = completion.choices[0].message.content
    print("RAW CLASSIFICATION RESPONSE:")
    print(raw_result)

    json_text = extract_json_from_text(raw_result)
    data = json.loads(json_text)

    return data.get("is_vehicle_request") is True


def extract_vehicle_data_llm(message):
    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0,
        messages=[
            {
                "role": "system",
                "content": """
You extract vehicle data from German customer emails.

Return ONLY one valid JSON object.
No markdown.
No explanation.

Return this schema exactly:

{
  "marke": null,
  "modell": null,
  "kraftstoff": null,
  "getriebe": null,
  "hubraum_l": null,
  "verkaufszahl": null,
  "bundesland": null,
  "kundenzufriedenheit": null,
  "jahr": null,
  "monat": null,
  "wochentag": null
}

Important:
- If a value is missing, return null.
- Do NOT invent missing values.
- Do NOT use defaults.
- Convert meanings:
  - Ottomotor / normaler Verbrenner / kein Diesel und kein Elektroauto => Benzin
  - schaltet selbst / wechselt die Gänge selbst / nicht manuell => Automatik
  - ungefähr zwei Liter => 2.0

Allowed brands:
Audi, Bmw, Mercedes-Benz, Opel, Volkswagen

Allowed models:
5Er, A4, A6, Astra, C-Klasse, Corsa,
E-Klasse, E-Tron, Eqe, Glc, Golf,
Grandland, I4, Id.4, Mokka, Passat,
Q5, Tiguan, X5

Allowed fuels:
Benzin, Diesel, Elektro, Hybrid

Allowed transmissions:
Automatik, Manuell
"""
            },
            {
                "role": "user",
                "content": message
            }
        ]
    )

    raw_result = completion.choices[0].message.content
    print("RAW EXTRACTION RESPONSE:")
    print(raw_result)

    json_text = extract_json_from_text(raw_result)
    return json.loads(json_text)