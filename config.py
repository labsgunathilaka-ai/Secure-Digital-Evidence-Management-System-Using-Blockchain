import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_DIR = os.path.join(BASE_DIR, "database")
STORAGE_DIR = os.path.join(BASE_DIR, "storage", "encrypted")

os.makedirs(DATABASE_DIR, exist_ok=True)
os.makedirs(STORAGE_DIR, exist_ok=True)

DATABASE_PATH = os.path.join(DATABASE_DIR, "secure_evidence.db")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "default_secret_key")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "jwt_secret_key")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{DATABASE_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = STORAGE_DIR