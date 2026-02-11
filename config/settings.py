import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("API_BASE_URL")
AUTH_ENDPOINT = os.getenv("AUTH_ENDPOINT")
RESET_ENDPOINT = os.getenv("RESET_ENDPOINT")

API_USER = os.getenv("API_USER")
API_PASSWORD = os.getenv("API_PASSWORD")
