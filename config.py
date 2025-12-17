import os
from datetime import timedelta

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("postgresql://postgres:[Zxcv2005$]@db.mjcbrtimmxvwuwznguoz.supabase.co:5432/postgres", "sqlite:///local.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    DEBUG = False
    TESTING = False