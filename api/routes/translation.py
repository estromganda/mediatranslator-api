from api.database.db import DB
import datetime
from fastapi import UploadFile, HTTPException, status, APIRouter, BackgroundTasks, Form
from fastapi.responses import FileResponse
from pathlib import Path
from pydantic import BaseModel, Field
import uuid
import os
from api.services.type import Project, TaskStatus
from api.services.service_runner import service
from typing import Annotated


class TranslationModel(BaseModel):
    id: int|None = None
    source_file: str|UploadFile
    source_lang: str = Field(..., min_length=2, max_length=5)
    target_lang: str = Field(..., min_length=2, max_length=5)


class TranslationTaskModel(BaseModel):
    id: int|None = None
    uuid: str | None = None
    name: str
    progression: int
    status: TaskStatus
    translation_id: int

    
router = APIRouter(
    prefix="/translate",
    tags=["Translation"],
    dependencies=[]
)

async def save_uploaded_file(file: UploadFile, project_uuid) -> str|None:
    project_folder = f"storage/private/projects/{project_uuid}"
    ext = Path(file.filename if file.filename is not None else 'mp4').suffix
    str_path = f"{project_folder}/input{ext}"
    dest_path = Path(str_path)
    allowed_video_extensions = [".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"]
    content_type = f"{file.content_type}"
    if ext not in allowed_video_extensions and not content_type.startswith("video"):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"file {dest_path}({content_type}) not support"
        )
    try:
        if not os.path.exists(project_folder):
            os.makedirs(project_folder)
        max_upload_size = int(os.getenv("MAX_UPLOAD_SIZE", 1024 * 1024 * 10))
        with dest_path.open("wb") as dest_file:
            file_size = 0
            while chunk := await file.read(1024 * 1024):
                file_size += len(chunk)
                if file_size > max_upload_size:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                        detail=f"file too long"
                    )
                dest_file.write(chunk)
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error: {e}")
        return None
    finally:
        await file.close()
    return str_path


@router.post("")
async def translate(item: Annotated[TranslationModel, Form()], background_tasks: BackgroundTasks):
    file = item.source_file
    project_uuid = str(uuid.uuid4().hex)
    if not isinstance(file, str):
        file = await save_uploaded_file(file=file, project_uuid=project_uuid)
        if file is None:
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Error file") 
        item.source_file = file
    current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    project_data = DB.table("projects").insert({
        "uuid": project_uuid,
        "source_file": str(item.source_file),
        "source_lang": item.source_lang,
        "status": TaskStatus.padding.value,
        "created_at": current_date,
        "updated_at": current_date,
    })
    translation = service.get_translation(project_data["id"], target_lang=item.target_lang)
    project_data["translations"] = [translation]
    project = Project.from_dict(project_data)
    # Run translation in background
    background_tasks.add_task(service.translate, project=project, target_lang=item.target_lang)
    return project_data


@router.post("/{translation_id}/translate-to/{lang}")
async def translate_to(translation_id: int, lang: str):
    translation = DB.table("translations").find(id=translation_id)
    if translation is None:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Translation not found"
        )
    project = DB.table("projects").find(id=translation["project_id"])
    if project is None:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Translation not found"
        )
    new_translation = DB.table("translations").where("project_id", "=", project["id"]).where("target_lang", "=", lang).get()
    if len(new_translation) == 0:
        row = DB.table("translations").insert({
            "target_lang": lang,
            "uuid": uuid.uuid8(),
            "project_id": project["id"],
            "status": TaskStatus.padding.value
        })
        # TO DO: Add bg task
        return row
    return new_translation[0]


@router.get("/{translation_id}")
async def get(translation_id: int):
    data = DB.table("translations").find(id=translation_id)
    if data is None:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Translation not found"
        )
    data["tasks"] = DB.table("tasks").where("translation_id", "=", id).get()
    return data


@router.get("/{task_uuid}")
async def get_task(task_uuid: str):
    table = DB.table("translation_tasks").where("translation_id", "=", task_uuid)
    table = table.where("uuid", "=", task_uuid)
    tasks = table.get()
    if len(tasks) == 0:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Translation not found"
        )
    return tasks[0]

@router.get("/{translation_uuid}/download")
async def get_file(translation_id: int):
    translations = DB.table("translations").where("translation_uuid", "=", translation_id).get()
    if not translations:
        raise HTTPException(status_code=404, detail="File not found")
    translation = translations[0]
    projects = DB.table("projects").where("id", "=", translation["project_id"]).get()
    file_name = f"storage/private/projects/{projects[0]["uuid"]}/translation_{translation["target_lang"]}/final.mp4"
    if not os.path.exists(file_name):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(
        path=file_name,
        media_type="audio/mpeg",
        filename=f"{projects[0]["uuid"]}.mp4",
    )