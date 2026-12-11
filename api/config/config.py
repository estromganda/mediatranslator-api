from dotenv import load_dotenv
import os
from enum import StrEnum

class DatabaseManagementSystem(StrEnum):
    sqlite = "sqlite"
    maridb = "mariadb"
    mysql = "mysql"

load_dotenv(".env", override=True)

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
    # TTS
    tts_cmp_model_name = "cpm"
    tts_compute_type = os.getenv("TTS_COMPUTE_TYPE", "float16")
    tts_device = os.getenv("TTS_DEVICE", "auto")
    tts_kokoro_model_name = "kokoro"
    tts_model = os.getenv("TTS_MODEL", tts_kokoro_model_name)
    cpm_model = os.getenv("CPM_MODEL", "openbmb/VoxCPM2")

    # Translator
    transtator_model_path = os.getenv("TRANSLATION_MODEL")
    transtator_tokenizer = os.getenv("TRANSLATION_TOKENIZER")
    translator_device = os.getenv("TRANSLATION_DEVICE", "auto")
    translator_compute_type = os.getenv("TRANSLATION_COMPUTE_TYPE", "int8")
    project_directory = "storage/private/projects"
