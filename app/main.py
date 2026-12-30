from typing import Union
from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks
import os
from pydantic import BaseModel
import logging
from logging.config import dictConfig
from app.logging.config import log_config
from app.utils import generate_affiliation_email_map, generate_email_map
from app.email import send_affiliation_email, send_user_email
from dotenv import load_dotenv


@asynccontextmanager
async def lifespan(app: FastAPI):
    # In case we need to do some initial setup
    yield


dictConfig(log_config)
logger = logging.getLogger('app-logger')
secrets_path = os.getenv("SECRETS_PATH")
load_dotenv(secrets_path)
email_to_user = generate_email_map()
email_to_affiliations = generate_affiliation_email_map()
app = FastAPI(lifespan=lifespan)


EDIT_LINK_RESPONSE = (
    "We received your email address and will be sending you an edit"
    " link shortly!"
)


class Email(BaseModel):
    email_address: str


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.post("/send-edit-link")
async def send_edit_link(email: Email, background_tasks: BackgroundTasks):
    email_address = email.email_address.lower()
    if email_address not in email_to_user:
        logger.info(f"email {email_address} not found in directory")
        return EDIT_LINK_RESPONSE
    user_config = email_to_user[email_address]
    background_tasks.add_task(send_user_email, user_config, email_address)
    logger.info(f"user config (truncated): {str(user_config)[0:100]}...")
    return EDIT_LINK_RESPONSE


@app.post("/send-affiliation-edit-link")
async def send_affiliation_edit_link(email: Email, background_tasks: BackgroundTasks):
    email_address = email.email_address.lower()
    if email_address not in email_to_affiliations:
        logger.info(f"email {email_address} not found in affiliation directory")
        return EDIT_LINK_RESPONSE
    affiliations = email_to_affiliations[email_address]
    background_tasks.add_task(send_affiliation_email, affiliations, email_address)
    logger.info(f"sending edit links for affiliations: {list(affiliations)}")
    return EDIT_LINK_RESPONSE
