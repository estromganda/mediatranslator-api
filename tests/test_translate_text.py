import datetime
from api.services.service_runner import ServiceHandler
from api.database.db import DB
from api.services.type import Project, TranscriptSegment
from api.providers.app_service_provider import AppServiceProvider

def get_project(project_uuid, src_lang:str):
    source_file = "tests/assets/video.mp4"
    current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    project = Project(
        id="0",
        source_lang=src_lang,
        source_file=source_file,
        uuid=project_uuid,
        created_at=current_date,
        updated_at=current_date
    )
    ls_project = DB.table("projects").where("uuid", "=", project_uuid).get()
    if len(ls_project) > 0:
        data = ls_project[0]
    else:
        data = DB.table("projects").insert({
            "source_file": project.source_file,
            "uuid": project.uuid,
            "status": project.status,
            "source_lang": src_lang,
            "created_at": project.created_at,
            "updated_at": project.updated_at
        })
    project.id = f"{data["id"]}"
    return project

def test_translate_text():
    src_lang = "fr"
    target_lang = "ru"
    text = """"
        Il y a des mots qu'on ne dit pas,
        Des sentiments qu'on garde en soi,
        Des rêves cachés au fond du cœur,
        Et des sourires qui cachent nos douleurs.

        La vie nous apprend à avancer,
        Même quand on a envie de pleurer,
        À garder l'espoir malgré les blessures,
        Et à croire encore aux belles aventures.

        Car après la pluie vient le soleil,
        Après la nuit, un jour qui s'émerveille.
        Et même si le chemin est parfois incertain,
        Il existe toujours une lumière au loin.
    """
    service_handler = AppServiceProvider()
    translator = service_handler.translate_service
    segments: list[TranscriptSegment] = [
        TranscriptSegment(
            text=text,
            start=0,
            end=10
        )
    ]
    translate_segments = translator.translate(segments=segments, source_lang=src_lang, target_lang=target_lang)
    print("Result: ===================================================")
    for seg in translate_segments:
        print(f"{seg.text}")
    print("============================================================")

if __name__ == "__main__":
    test_translate_text()
