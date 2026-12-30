import logging
import json
import os
import aiosmtplib
import base64
from email.message import EmailMessage


logger = logging.getLogger('app-logger')


def encode_form_data(form_data: dict) -> str:
    encoded_json = json.dumps(form_data).encode()
    return base64.urlsafe_b64encode(encoded_json).decode()


def generate_edit_link(user_config: dict) -> str:
    base_url = "https://cloud.watonomous.ca/docs/utilities/onboarding-form"
    edit_link = f"{base_url}?initialformdatab64={encode_form_data(user_config)}"
    logger.debug(f"Edit link (truncated): {edit_link[0:100]}...")

    return edit_link


def generate_user_message(user_config: dict) -> str:
    name: str = user_config.get("general", {}).get("name")
    if name is None:
        name = "WATcloud user"

    return (
        f"Hello {name},<br><br>"
        f"Greetings from WATcloud! Your WATcloud user config edit link is ready for you:<br>"
        f"<a href=\"{generate_edit_link(user_config)}\">Edit Link</a>"
    )


def generate_email_content(message_html: str) -> str:
    email_body = (
        f"<html>"
        f"<head></head>"
        f"<body><p>"
        f"{message_html}<br><br>"
        f"If you have any questions or need assistance, don't hesitate to reach out" 
        f" to your WATcloud contact or the WATcloud team at"
        f" <a href=\"mailto:infra-outreach@watonomous.ca\">infra-outreach@watonomous.ca</a>.<br><br>"
        f"Vroom vroom,<br>"
        f"WATcloud Team.<br>"
        f"</p></body>"
        f"<html>"
    )
    return email_body


async def send_user_email(user_config: dict, email_address: str) -> None:
    await send_email(email_address, "WATcloud User Config Edit Link", generate_user_message(user_config))


async def send_email(email_address: str, subject: str, message_html: str) -> None:
    message = EmailMessage()
    message["From"] = "onboarding-noreply@watonomous.ca"
    message["To"] = email_address
    message["Subject"] = subject
    message["Reply-To"] = "infra-outreach@watonomous.ca"
    message.set_content(generate_email_content(message_html), subtype='html')

    username = os.getenv("EMAIL_ADDRESS")
    password = os.getenv("EMAIL_PASSWORD")
    if username is None or password is None:
        logger.error("environent variables for email credentials not set!")
        return
    
    await aiosmtplib.send(
        message, 
        hostname="smtp.gmail.com", 
        port=587,
        username=username,
        password=password
    )
