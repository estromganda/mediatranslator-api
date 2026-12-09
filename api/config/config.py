from dotenv import load_dotenv
import os
from enum import StrEnum

class DatabaseManagementSystem(StrEnum):
    sqlite = "sqlite"
    maridb = "mariadb"
    mysql = "mysql"

load_dotenv(".env")

class Config:
    dms = DatabaseManagementSystem.sqlite

    if os.getenv("DMS") == "mariadb":
        dms = DatabaseManagementSystem.maridb

    if os.getenv("DMS") == "mysql":
        dms = DatabaseManagementSystem.mysql

    database = os.getenv("DATABASE", "database.sqlite")
    host = os.getenv("HOST", "localhost")
    port = os.getenv("DB_HOST", 3306)
    user = os.getenv("DB_USER", "roor")
    password = os.getenv("DB_PASSWORD")

    ffmpeg = os.getenv("FFMPEG", "ffmpeg")
    tts_cmp_model_name = "cpm"
    tts_kokoro_model_name = "kokoro"
    tts_model = os.getenv("TTS_MODEL", tts_kokoro_model_name)
    cpm_model = os.getenv("CPM_MODEL", "openbmb/VoxCPM2")
    projet_directory = "storage/private/projets"
