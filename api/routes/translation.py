from api.database.db import DB
from fastapi import UploadFile, HTTPException, status, APIRouter
from pathlib import Path
import uuid
import os
from api.models.type import TranslationModel, TaskStatus

router = APIRouter(
    prefix="/translation",
    tags=["Translation"],
    dependencies=[]
)

async def save_uploadfile(file: UploadFile) -> Path:
    dest_path = Path(f"storage/private{uuid.uuid8()}.{Path(file.filename if file.filename is not None else '').suffix}")
    ALLOWED_VIDEO_EXTENSIONS = [".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"]
    content_type = f"{file.content_type}"
    if dest_path.suffix.lower() not in ALLOWED_VIDEO_EXTENSIONS or content_type.startswith("video"):
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"file {content_type} not support"
        )
    try:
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
    except:
        raise
    finally:
        await file.close()
    return dest_path

@router.get("")
async def translate(item: TranslationModel):
    file_path = None
    file = item.source_file
    if isinstance(file, UploadFile):
        file = await save_uploadfile(file=file)
        item.source_file = file.name      

    item.uuid = str(uuid.uuid8())
    projet = DB.table("projet").insert({
        "uuid": item.uuid,
        "source_file": str(item.source_file),
        "status": TaskStatus.padding.value
    })
    ls_translation = []
    for lang in item.targets_languages:
        row = DB.table("translations").insert({
            "target_lang": lang,
            "uuid": item.uuid,
            "projet_id": projet["id"],
            "status": TaskStatus.padding.value
        })
        if isinstance(row["id"], int):
            item.id = row["id"]
        item.status = TaskStatus.padding
        ls_translation.append(row)
        # TO DO: Add bg task
    projet["translations"] = ls_translation
    return projet


@router.post("/{translation_id}/translate-to/{lang}")
async def translate_to(translation_id: int, lang: str):
    translation = DB.table("translations").find(id=translation_id)
    if translation is None:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Translation not found"
        )
    projet = DB.table("projets").find(id=translation["projet_id"])
    if projet is None:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Translation not found"
        )
    new_translation = DB.table("translations").where("projet_id", "=", projet["id"]).where("target_lang", "=", lang).get()
    if len(new_translation) == 0:
        row = DB.table("translations").insert({
            "target_lang": lang,
            "uuid": uuid.uuid8(),
            "projet_id": projet["id"],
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


@router.get("/{translation_id}/{task_uuid}")
async def get_task(translation_id: int, task_uuid: str):
    table = DB.table("translation_tasks").where("translation_id", "=", task_uuid)
    table = table.where("uuid", "=", task_uuid)
    tasks = table.get()
    if len(tasks) == 0:
        return HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Translation not found"
        )
    return tasks[0]

