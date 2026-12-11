import datetime
from api.services.service_runner import ServiceHandler
from api.database.db import DB
from api.services.type import Project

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

def main():
    src_lang = "fr"
    target_lang = "en"
    project_uuid = f"teste_full_service"
    project = get_project(project_uuid, src_lang=src_lang)
    service_handler = ServiceHandler()
    service_handler.translate(project=project, target_lang=target_lang)
    input("Press any key to continue...")

if __name__ == "__main__":
    main()
