from api.config.config import Config
from asyncio import tasks
import datetime
import json
import os

from api.services.type import (AudioSegment, Projet, Task, TaskName, TaskStatus,
    TranscriptedSegment, Translation)
from api.database.db import DB
import uuid
from api.providers.app_service_provider import app_service_provider
from api.services.tts.base import BaseTextToSpeechService


LANG_CODES = {
    'en-us': 'a',
    'en': 'a',
    'en-gb': 'b',
    'es': 'e',
    'fr': 'f',
    'fr-fr': 'f',
    'hi': 'h',
    'it': 'i',
    'pt-br': 'p',
    'ja': 'j',
    'zh': 'z',
}

class ServiceHandler:

    def __init__(self):
        pass


    def create_work_directory(self, projet: Projet, translation: Translation):
        # Create work directory for the project if it doesn't exist
        work_dir = os.path.join(Config.projet_directory, projet.uuid)
        translation_work_dir = os.path.join(work_dir, f"translation_{translation.target_lang}")
        audio_segment_directory = os.path.join(work_dir, f"audio_seg")

        if not os.path.exists(work_dir):
            os.makedirs(work_dir)
        if not os.path.exists(translation_work_dir):
            os.makedirs(translation_work_dir)
        if not os.path.exists(audio_segment_directory):
            os.makedirs(audio_segment_directory)

        return (work_dir, translation_work_dir, audio_segment_directory)


    @staticmethod
    def get_translation(projet_id: str|int, target_lang: str) -> Translation:
        translation_data = DB.table("translations").where("projet_id", "=", str(projet_id)).where("target_lang", "=", target_lang).get()
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if len(translation_data) == 0:
            translation = DB.table("translations").insert({
                "target_lang": target_lang,
                "uuid": str(uuid.uuid4()),
                "projet_id": projet_id,
                "status": TaskStatus.padding.value,
                "created_at": current_date,
                "updated_at": current_date,
            })
        else:
            translation = translation_data[0]
            translation["status"] = TaskStatus.padding.value
            DB.table("translations").where("id", "=", translation["id"]).update({
                "status": TaskStatus.padding.value
            })
        return Translation(
            id=f"{translation['id']}",
            uuid=f"{translation['uuid']}",
            projet_id=f"{translation['projet_id']}",
            target_lang=f"{translation['target_lang']}",
            status=TaskStatus.padding,
            created_at=f"{translation['created_at']}",
            updated_at=f"{translation['updated_at']}"
        )

    def get_task(self, translation: Translation, task_name: str) -> Task:
        tasks = DB.table("translation_tasks").where("translation_id", "=", translation.id).where("name", "=", task_name).get()
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if len(tasks) == 0:
            task = DB.table("translation_tasks").insert({
                "uuid": str(uuid.uuid4()),
                "translation_id": translation.id,
                "name": task_name,
                "status": TaskStatus.padding.value,
                "created_at": current_date,
                "updated_at": current_date
            })
        else:
            task = tasks[0]
            task["status"] = TaskStatus.padding.value
            task["updated_at"] = current_date
            DB.table("translation_tasks").where("id", "=", task["id"]).update({
                "status": TaskStatus.padding.value,
                "updated_at": current_date
            })
        return Task(
            id=f"{task['id']}",
            translation_id=f"{task['translation_id']}",
            name=f"{task['name']}",
            status=TaskStatus.padding,
            created_at=f"{task['created_at']}",
            updated_at=f"{task['updated_at']}"
        )


    def update_task_status(self, task: Task, status: TaskStatus):
        task.status = status
        task.updated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        DB.table("translation_tasks").where("id", "=", task.id).update({
            "status": status.value,
            "updated_at": task.updated_at
        })

    def update_translation_status(self, translation: Translation, status: TaskStatus):
        translation.status = status
        translation.updated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        DB.table("translations").where("id", "=", translation.id).update({
            "status": status.value,
            "updated_at": translation.updated_at
        })

    def update_projet(self, projet: Projet, status: TaskStatus):
        projet.status = status
        projet.updated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        DB.table("projets").where("id", "=", projet.id).update({
            "status": status.value,
            "updated_at": projet.updated_at
        })
    
    def translate(self, projet: Projet, target_lang: str):
        translation = self.get_translation(projet.id, target_lang)
        self.update_translation_status(translation, TaskStatus.running)

        # Create work directory for the project if it doesn't exist
        work_dir, translation_work_dir, audio_seg_dir = self.create_work_directory(projet, translation)

        # Extract audio from the source file
        task = self.get_task(translation, TaskName.audioExtraction)
        output_audio_file = os.path.join(work_dir, "audio_pist.mp3")
        if task.status != TaskStatus.completed.value and not os.path.exists(output_audio_file):
            print(f"Extract audio from the source file ({task.status}), {task.status != TaskStatus.completed.value} {os.path.exists(output_audio_file)}")
            app_service_provider.audio_extraction_service.extract_audio(
                input_file=projet.source_file,
                output_file=output_audio_file,
            )
            self.update_task_status(task, TaskStatus.completed)
        else:
            print("Skiped audio extraction. Already exists")

        # Perform speech-to-text transcription
        task = self.get_task(translation, TaskName.speechToText)
        output_transcription_file = os.path.join(translation_work_dir, "transcription.json")
        print("Perform speech-to-text transcription")
        if task.status != TaskStatus.completed and not os.path.exists(output_transcription_file):
            transcripted_segments = app_service_provider.speech_to_text_service.transcribe(
                audio_file_path=output_audio_file,
                translation=translation,
            )
            # Save the transcripted segments to a JSON file
            with open(output_transcription_file, "w", encoding="utf-8") as f:
                f.write(json.dumps([{
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text,
                    "file_path": segment.file_path,
                } for segment in transcripted_segments], ensure_ascii=False, indent=4))
        else:
            print("Skiped speech-to-text: alredy exists")
            # Load the transcripted segments from the existing JSON file
            with open(output_transcription_file, "r", encoding="utf-8") as f:
                transcripted_segments_data = json.load(f)
                transcripted_segments = [
                    TranscriptedSegment(
                        start=segment_data["start"],
                        end=segment_data["end"],
                        text=segment_data["text"],
                        file_path=segment_data["file_path"]
                    ) for segment_data in transcripted_segments_data
                ]
        # Cut audio according transcripted segments
        if Config.tts_model == Config.tts_cmp_model_name:
            print("Chunking audio")
            app_service_provider.audio_extraction_service.extract_chuncks(
                audio_file=output_audio_file,
                segments=transcripted_segments,
                folder=audio_seg_dir
            )
        print("Perform translation")
        # Perform translation
        task = self.get_task(translation, TaskName.translating)
        output_translation_file = os.path.join(translation_work_dir, f"translation_{target_lang}.json")
        translated_segments: list[TranscriptedSegment] = []

        if task.status != TaskStatus.completed.value and not os.path.exists(output_translation_file):
            translated_segments = app_service_provider.translate_service.translate(
                source_lang=projet.source_lang,
                target_lang=target_lang,
                segments=transcripted_segments,
            )
            # Save the translated segments to a JSON file
            print("Saving the translated segments to a JSON file")
            with open(output_translation_file, "w", encoding="utf-8") as f:
                f.write(json.dumps([{
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text,
                    "file_path": segment.file_path
                } for segment in translated_segments], ensure_ascii=False, indent=4))
        else:
            # Load the translated segments from the existing JSON file
            print("Skiped translation: already exists")
            with open(output_translation_file, "r", encoding="utf-8") as f:
                translated_segments_data = json.load(f)
                translated_segments = [
                    TranscriptedSegment(
                        start=segment_data["start"],
                        end=segment_data["end"],
                        text=segment_data["text"],
                        file_path=segment_data["file_path"]
                    ) for segment_data in translated_segments_data
                ]
        self.update_task_status(task, TaskStatus.completed)

        print("Perform text-to-speech synthesis")
        # Perform text-to-speech synthesis
        task = self.get_task(translation, TaskName.textToSpeech)
        tts_output_folder = os.path.join(translation_work_dir, f"tts_{target_lang}")
        if not os.path.exists(tts_output_folder):
            os.makedirs(tts_output_folder)
        audio_segments: list[AudioSegment] = []
        not_exist_segements:list[TranscriptedSegment] = []
        for seg in translated_segments:
            file = BaseTextToSpeechService.get_segment_file(folder=tts_output_folder, start=seg.start, end=seg.end)
            audio_segments.append(AudioSegment(
                audio_file=file,
                start=seg.start,
                end=seg.end
            ))                
            if not os.path.exists(file):
                not_exist_segements.append(seg)
        if len(not_exist_segements) > 0:
            if task.status != TaskStatus.running.value:
                self.update_task_status(task, TaskStatus.running)
            lang_code = LANG_CODES[target_lang] if target_lang in LANG_CODES else "f"
            print("Generating tts")
            app_service_provider.text_to_speech_service.generate(
                segments=not_exist_segements,
                save_folder=tts_output_folder,
                lang_code=lang_code
            )
            print(f"Lang code: {lang_code}")
            self.update_task_status(task, TaskStatus.completed)                
        else:
            print("Skyped text-to-speech synthesis")

        assert len(audio_segments) == len(translated_segments), "Mismatch between audio segments and translated segments"
        self.update_task_status(task, TaskStatus.completed)

        print("Combine the audio segments into a single output file")
        # Combine the audio segments into a single output file
        task = self.get_task(translation, TaskName.audioMuxing)
        ext = projet.source_file.split(".")[-1]
        final_file = os.path.join(translation_work_dir, f"final.mp4")
        
        if task.status != TaskStatus.completed.value and not os.path.exists(final_file):
            print("Muxing audios files")
            # Extract noce
            noise_audio_file = os.path.join(work_dir, "noise_pist.wav")
            if not os.path.exists(noise_audio_file):
                print("Extract noise")
                noise_audio_file = app_service_provider.audio_extraction_service.extract_noise(
                    source_file=projet.source_file,
                    output_file=noise_audio_file
                )
            else:
                print("Skyped nose extraction. File exists")
            result = app_service_provider.audio_muxing_service.mux_audio(
                segments=audio_segments,
                video_path=projet.source_file,
                output_file=final_file,
                noise_file=noise_audio_file
            )
            if result:
                print("Mixing media (video + audio)")
            else:
                print("Error occured when muxing audios file")
            self.update_task_status(task, TaskStatus.completed if result else TaskStatus.failed)
        else:
            print("Skyed Mixing media (video + audio). File exists")
        print("Update the translation status to completed")
        # Update the translation status to completed
        self.update_translation_status(translation, TaskStatus.completed)

        # Update the projet status to completed
        self.update_projet(projet, TaskStatus.completed)
        print("Finished")
        return True


service = ServiceHandler()