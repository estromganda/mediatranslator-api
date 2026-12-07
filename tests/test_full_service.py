import datetime
from api.services.service_runner import ServiceHandler
from api.database.db import DB
from api.services.type import Projet
from kokoro.pipeline import ALIASES, LANG_CODES

def get_projet(projet_uuid, src_lang:str):
    source_file = "tests/assets/video.mp4"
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

def main():
    src_lang = "fr"
    target_lang = "ru"
    projet_uuid = f"teste_full_service"
    projet = get_projet(projet_uuid, src_lang=src_lang)
    service_handler = ServiceHandler()
    service_handler.translate(projet=projet, target_lang=target_lang)
    input("Press any key to continue...")

if __name__ == "__main__":
    main()
