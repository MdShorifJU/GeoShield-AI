
import os
import smtplib
import requests

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

load_dotenv()


# Email Configuration
EMAIL_SENDER = os.getenv("EMAIL_SENDER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
EMAIL_RECEIVER = os.getenv("EMAIL_RECEIVER")

# Twilio Configuration
TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

ALERT_RISK_LEVELS = os.getenv(
    "ALERT_RISK_LEVELS", "HIGH,SEVERE"
).split(",")


def send_email_alert(subject, message, receiver=None):

    receiver = receiver or EMAIL_RECEIVER

    if not all([EMAIL_SENDER, EMAIL_PASSWORD, receiver]):
        return {
            "success": False,
            "message": "Email credentials are not configured."
        }

    try:
        email = MIMEMultipart()

        email["From"] = EMAIL_SENDER
        email["To"] = receiver
        email["Subject"] = subject

        email.attach(MIMEText(message, "plain"))

        with smtplib.SMTP("smtp.gmail.com", 587) as server:

            server.starttls()

            server.login(
                EMAIL_SENDER,
                EMAIL_PASSWORD
            )

            server.sendmail(
                EMAIL_SENDER,
                receiver,
                email.as_string()
            )

        return {
            "success": True,
            "message": "Email alert sent successfully."
        }

    except Exception as e:

        return {
            "success": False,
            "message": str(e)
        }


def send_sms_alert(phone_number, message):

    if not all([
        TWILIO_ACCOUNT_SID,
        TWILIO_AUTH_TOKEN,
        TWILIO_PHONE_NUMBER
    ]):
        return {
            "success": False,
            "message": "Twilio credentials are not configured."
        }

    if not phone_number:
        return {
            "success": False,
            "message": "Receiver phone number is missing."
        }

    url = (
        f"https://api.twilio.com/2010-04-01/"
        f"Accounts/{TWILIO_ACCOUNT_SID}/Messages.json"
    )

    payload = {
        "From": TWILIO_PHONE_NUMBER,
        "To": phone_number,
        "Body": message
    }

    try:
        response = requests.post(
            url,
            data=payload,
            auth=(
                TWILIO_ACCOUNT_SID,
                TWILIO_AUTH_TOKEN
            ),
            timeout=20
        )

        response.raise_for_status()

        return {
            "success": True,
            "message": "SMS alert submitted successfully."
        }

    except requests.exceptions.RequestException as e:

        return {
            "success": False,
            "message": str(e)
        }


def send_flood_alert(
    district,
    risk_level,
    rainfall=0,
    water_level=None,
    danger_level=None,
    phone_number=None
):

    risk_level = risk_level.upper().strip()

    if risk_level not in [
        level.strip().upper()
        for level in ALERT_RISK_LEVELS
    ]:
        return {
            "success": True,
            "alert_sent": False,
            "message": "No alert required for this risk level."
        }

    subject = f"Flood Warning - {district}"

    message = f"""
FLOOD WARNING - BANGLADESH

District: {district}
Risk Level: {risk_level}

Rainfall: {rainfall} mm
Water Level: {water_level if water_level is not None else 'Unavailable'} m
Danger Level: {danger_level if danger_level is not None else 'Unavailable'} m

Please follow official disaster management instructions.
Stay alert and move to a safe location if authorities advise evacuation.

FloodGuard AI - Bangladesh
"""

    email_result = send_email_alert(
        subject,
        message
    )

    sms_result = send_sms_alert(
        phone_number,
        f"FloodGuard Alert: {district} - {risk_level}. "
        f"Rainfall: {rainfall} mm. "
        "Follow official safety instructions."
    ) if phone_number else {
        "success": False,
        "message": "No phone number provided."
    }

    return {
        "success": email_result["success"] or sms_result["success"],
        "alert_sent": (
            email_result["success"] or sms_result["success"]
        ),
        "email": email_result,
        "sms": sms_result
    }



if __name__ == "__main__":

    result = send_flood_alert(
        district="Sunamganj",
        risk_level="HIGH",
        rainfall=85,
        water_level=6.5,
        danger_level=6.0,
        phone_number="+8801346658477"
    )

    print(result)
