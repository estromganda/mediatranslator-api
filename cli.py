import datetime
from api.services.service_runner import ServiceHandler
from api.database.db import DB
from api.services.type import Projet
import argparse
from api.config.config import Config
import os
from pathlib import Path
from scrypts.create_database import create_database
import shutil

def get_projet(projet_uuid, source_file: str, src_lang:str):
    current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")    
    projet = Projet(
        id="0",
        source_lang=src_lang,
        source_file=source_file,
        uuid=projet_uuid,
        created_at=current_date,
        updated_at=current_date
    )
    ls_projet = DB.table("projets").where("uuid", "=", projet_uuid).get()
    if len(ls_projet) > 0:
        data = ls_projet[0]
    else:
        data = DB.table("projets").insert({
            "source_file": projet.source_file,
            "uuid": projet.uuid,
            "status": projet.status,
            "source_lang": src_lang,
            "created_at": projet.created_at,
            "updated_at": projet.updated_at
        })
    projet.id = f"{data["id"]}"
    return projet

suports_languages = [
    "ar",  # Arabe
    "zh",  # Chinois
    "en",  # Anglais
    "fr",  # Français
    "de",  # Allemand
    "hi",  # Hindi
    "id",  # Indonésien
    "it",  # Italien
    "ja",  # Japonais
    "ko",  # Coréen
    "ms",  # Malais
    "nl",  # Néerlandais
    "pl",  # Polonais
    "pt",  # Portugais
    "ru",  # Russe
    "es",  # Espagnol
    "th",  # Thaï
    "tr",  # Turc
    "vi",  # Vietnamien
]

def check_ffmpeg(ffmpeg: str):
    if not shutil.which("ffmpeg") and not Path("ffmpeg").exists():
        download_path = "https://www.ffmpeg.org/download.html"
        print(f"{ffmpeg} not exists. Please downlond and install it from {download_path} before continue")
        exit(1)
        


def main():
    parser = argparse.ArgumentParser(
        description="Media translator cli",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--src", required=True)
    parser.add_argument("--src-lang", required=True, type=str, choices=suports_languages)
    parser.add_argument("--dest-lang", required=True, type=str, choices=suports_languages)
    parser.add_argument("--dir", type=str, required=True, help="Destination directory")
    parser.add_argument("--ffmpeg", type=str, default="ffmpeg", help="FFMPEG Commande")

    args = parser.parse_args()
    src_lang = args.src_lang
    dest_lang = args.dest_lang
    source_file = args.src
    dest_directory = args.dir
    Config.ffmpeg = args.ffmpeg
    check_ffmpeg(Config.ffmpeg)

    if not os.path.exists(source_file):
        print(f"{source_file} not exists")

    if not os.path.exists(dest_directory):
        try:
            os.makedirs(dest_directory)
        except OSError as e:
            print(f"Directory {dest_directory} not exists and cannot be created. {e}")
            exit(1)
        exit(1)
    Config.projet_directory = dest_directory
    Config.database = os.path.join(dest_directory, "db.sqlite")
    if not os.path.exists(Config.database):
        create_database(verbose=False)
    
    projet_uuid = f"translation_{Path(source_file).stem}"
    
    print(f"Src: {source_file}\nSrc_lang: {src_lang}\nDest lang: {dest_lang}\nDest_dir: {dest_directory}")
    
    projet = get_projet(projet_uuid, source_file=source_file,  src_lang=src_lang)
    service_handler = ServiceHandler()
    service_handler.translate(projet=projet, target_lang=dest_lang)
    input("Press enter to continue...")

if __name__ == "__main__":
    main()


