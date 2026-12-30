import logging
import os
import json
from typing import Union


logger = logging.getLogger('app-logger')


def generate_email_map() -> "Union[dict[str, dict], None]":
    """
    Returns a map of lowercased user emails
    to the corresponding user configs.
    """
    path = os.getenv("DIRECTORY_FILE_PATH")
    if path is None:
        logger.error("Env var to user configs not set!")
        return
    logger.info(f"Path to user configs: {path}")
    email_map = {}
    with open(path) as f:
        user_directory: list[dict] = json.load(f)

    for user in user_directory:
        try:
            contact_emails: list[str] = user["general"]["contact_emails"]
            for contact_email in contact_emails:
                contact_email = contact_email.lower()
                email_map[contact_email] = user
        except KeyError as error:
            logger.error(f"Key Error: {error}")

    logger.info(f"email map size: {len(email_map)}")
    return email_map


def generate_affiliation_email_map() -> "dict[str, dict[str, dict]]":
    """
    Returns a map of lowercased contact emails to the affiliations
    they are a contact for, keyed by affiliation slug.
    """
    email_map = {}
    for slug, affiliation in load_affiliation_directory().items():
        for contact_email in affiliation["contact_emails"]:
            email_map.setdefault(contact_email.lower(), {})[slug] = affiliation

    logger.info(f"affiliation email map size: {len(email_map)}")
    return email_map


def load_affiliation_directory() -> "dict[str, dict]":
    """
    Returns a map of affiliation slugs (file names without the extension)
    to affiliation configs. Empty if there is no affiliation data, so that
    user edit links work without it.
    """
    path = os.getenv("AFFILIATION_DIRECTORY_FILE_PATH")
    if path is None or not os.path.exists(path):
        logger.warning(f"No affiliation data found! Path: {path}")
        return {}
    with open(path) as f:
        return json.load(f)


def load_user_directory():
    path = os.getenv("DIRECTORY_FILE_PATH")
    if path is None:
        logger.error("Env var to user configs not set!")
        return
    logger.info(f"Path to user configs: {path}")
    with open(path) as f:
        user_directory: list[dict] = json.load(f)
    return user_directory
