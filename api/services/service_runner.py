from api.config.config import Config
from asyncio import tasks
import datetime
import json
import os

from api.services.type import (AudioSegment, Project, SegmentWord, Task, TaskName, TaskStatus,
                               TranscriptSegment, Translation)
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


    @staticmethod
    def create_work_directory(project: Project, translation: Translation):
        # Create work directory for the project if it doesn't exist
        work_dir = os.path.join(Config.project_directory, project.uuid)
        translation_work_dir = os.path.join(work_dir, f"translation_{translation.target_lang}")
        audio_segment_directory = os.path.join(work_dir, f"audio_seg")

        if not os.path.exists(work_dir):
            os.makedirs(work_dir)
        if not os.path.exists(translation_work_dir):
            os.makedirs(translation_work_dir)
        if not os.path.exists(audio_segment_directory):
            os.makedirs(audio_segment_directory)

        return work_dir, translation_work_dir, audio_segment_directory


    @staticmethod
    def get_translation(project_id: str | int, target_lang: str) -> Translation:
        translation_data = DB.table("translations").where("project_id", "=", str(project_id)).where("target_lang", "=", target_lang).get()
        current_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if len(translation_data) == 0:
            translation = DB.table("translations").insert({
                "target_lang": target_lang,
                "uuid": str(uuid.uuid4()),
                "project_id": project_id,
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
            project_id=f"{translation['project_id']}",
            target_lang=f"{translation['target_lang']}",
            status=TaskStatus.padding,
            created_at=f"{translation['created_at']}",
            updated_at=f"{translation['updated_at']}"
        )

    @staticmethod
    def get_task(translation: Translation, task_name: str) -> Task:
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


    @staticmethod
    def update_task_status(task: Task, status: TaskStatus):
        task.status = status
        task.updated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        DB.table("translation_tasks").where("id", "=", task.id).update({
            "status": status.value,
            "updated_at": task.updated_at
        })

    @staticmethod
    def update_translation_status(translation: Translation, status: TaskStatus):
        translation.status = status
        translation.updated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        DB.table("translations").where("id", "=", translation.id).update({
            "status": status.value,
            "updated_at": translation.updated_at
        })

    @staticmethod
    def update_project(project: Project, status: TaskStatus):
        project.status = status
        project.updated_at = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        DB.table("projects").where("id", "=", project.id).update({
            "status": status.value,
            "updated_at": project.updated_at
        })
    
    def translate(self, project: Project, target_lang: str):
        translation = self.get_translation(project.id, target_lang)
        self.update_translation_status(translation, TaskStatus.running)

        # Create work directory for the project if it doesn't exist
        work_dir, translation_work_dir, audio_seg_dir = self.create_work_directory(project, translation)

        # 1. Extract audio from the source file
        task = self.get_task(translation, TaskName.audioExtraction)
        output_audio_file = os.path.join(work_dir, "vocal_pist.wav")
        no_vocal_audio_file = os.path.join(work_dir, "no_vocal_pist.wav")
        if not os.path.exists(output_audio_file) or not os.path.exists(no_vocal_audio_file):
            print(f"Extract audio from the source file (status {task.status})")
            output_audio_pist = os.path.join(work_dir, "audio_pist.mp3")
            if not os.path.exists(output_audio_pist):
                app_service_provider.audio_extraction_service.extract_audio(
                    input_file=project.source_file,
                    output_file=output_audio_pist,
                )
            app_service_provider.audio_extraction_service.separate_audio(
                input_file=output_audio_pist,
                vocal_path=output_audio_file,
                no_vocal_path=no_vocal_audio_file
            )
            self.update_task_status(task, TaskStatus.completed)
        else:
            print("Skipped audio extraction. Audio post already exists")

        # 2. Perform speech-to-text transcription
        task = self.get_task(translation, TaskName.speechToText)
        transcript_segments: list[TranscriptSegment] = []
        output_transcription_file = os.path.join(work_dir, "transcription.json")
        if not os.path.exists(output_transcription_file):
            print("Perform speech-to-text transcription")
            transcript_segments = app_service_provider.speech_to_text_service.transcribe(
                audio_file_path=output_audio_file,
                language=project.source_lang
            )
            # Save the transcript segments to a JSON file
            with open(output_transcription_file, "w", encoding="utf-8") as f:
                f.write(json.dumps([{
                    "start": segment.start,
                    "end": segment.end,
                    "text": segment.text,
                    "file_path": segment.file_path,
                    "words": [
                        {
                            "start": w.start,
                            "end": w.end,
                            "text": w.text
                        } for w in segment.words
                    ]
                } for segment in transcript_segments], ensure_ascii=False, indent=4))
        else:
            print("Skipped speech-to-text. File already exists")
            # Load the transcript segments from the existing JSON file
            with open(output_transcription_file, "r", encoding="utf-8") as f:
                transcript_segments_data = json.load(f)
                transcript_segments = [
                    TranscriptSegment(
                        start=segment_data["start"],
                        end=segment_data["end"],
                        text=segment_data["text"],
                        file_path=segment_data["file_path"],
                        words=[
                            SegmentWord(
                                start= word["start"],
                                end= word["end"],
                                text= word["text"]
                            ) 
                            for word in (segment_data["words"] if "words" in segment_data.keys() else [])
                        ]
                    ) for segment_data in transcript_segments_data
                ]
        # 3. Cut audio according transcript segments
        if Config.tts_model == Config.tts_cmp_model_name:
            print("Chunking audio")
            subtitle_output_file = app_service_provider.audio_extraction_service.extract_chuncks(
                audio_file=output_audio_file,
                segments=transcript_segments,
                folder=audio_seg_dir
            )
        print("Perform translation")
        # 4. Perform translation
        task = self.get_task(translation, TaskName.translating)
        output_translation_file = os.path.join(translation_work_dir, f"translation_{target_lang}.json")
        translated_segments: list[TranscriptSegment] = []

        if task.status != TaskStatus.completed.value and not os.path.exists(output_translation_file):
            translated_segments = app_service_provider.translate_service.translate(
                source_lang=project.source_lang,
                target_lang=target_lang,
                segments=transcript_segments,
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
            print("Skipped translation: already exists")
            with open(output_translation_file, "r", encoding="utf-8") as f:
                translated_segments_data = json.load(f)
                translated_segments = [
                    TranscriptSegment(
                        start=segment_data["start"],
                        end=segment_data["end"],
                        text=segment_data["text"],
                        file_path=segment_data["file_path"]
                    ) for segment_data in translated_segments_data
                ]
        self.update_task_status(task, TaskStatus.completed)

        # 5. Perform text-to-speech synthesis
        task = self.get_task(translation, TaskName.textToSpeech)
        tts_output_folder = os.path.join(translation_work_dir, f"tts_{target_lang}")
        if not os.path.exists(tts_output_folder):
            os.makedirs(tts_output_folder)
        audio_segments: list[AudioSegment] = []
        not_exist_segments:list[TranscriptSegment] = []
        for index, seg in enumerate(translated_segments):
            file = BaseTextToSpeechService.get_segment_file(folder=tts_output_folder, start=seg.start, end=seg.end)
            audio_segment = AudioSegment(
                audio_file=file,
                start=seg.start,
                end=seg.end
            )
            audio_segments.append(audio_segment)                
            if not os.path.exists(file):
                not_exist_segments.append(seg)
        if len(not_exist_segments) > 0:
            if task.status != TaskStatus.running.value:
                self.update_task_status(task, TaskStatus.running)
            lang_code = LANG_CODES[target_lang] if target_lang in LANG_CODES else "f"
            print("Perform text-to-speech synthesis")
            app_service_provider.text_to_speech_service.generate(
                segments=not_exist_segments,
                save_folder=tts_output_folder,
                lang_code=lang_code
            )
            self.update_task_status(task, TaskStatus.completed)
        else:
            print("Skyped text-to-speech synthesis. Exists")

        assert len(audio_segments) == len(translated_segments), "Mismatch between audio segments and translated segments"
        self.update_task_status(task, TaskStatus.completed)

        # 6. Subtitle
        subtitle_output_file = os.path.join(translation_work_dir, "subtitle_txt.srt")
        if not os.path.exists(subtitle_output_file):
            print("Generating subtitle")
            app_service_provider.subtile_service.generate_srt(translated_segments, subtitle_output_file)
        else:
            print("Skyped subtitle generating. File exists")
        print("Combine the audio segments into a single output file")

        # 7. Combine the audio segments into a single output file
        task = self.get_task(translation, TaskName.audioMixing)
        ext = project.source_file.split(".")[-1]
        final_file = os.path.join(translation_work_dir, f"final.mp4")
        
        if task.status != TaskStatus.completed.value or not os.path.exists(final_file):
            print("Mixing audios files")
            result = app_service_provider.audio_muxing_service.mux_audio(
                segments=audio_segments,
                video_path=project.source_file,
                output_file=final_file,
                subtitle_file=subtitle_output_file,
                no_vocal_file=no_vocal_audio_file
            )
            if result:
                print("Mixing media (video + audio)")
            else:
                print("Error occurred when mixing audios file")
            self.update_task_status(task, TaskStatus.completed if result else TaskStatus.failed)
        else:
            print("Skyped Mixing media (video + audio). File exists")
        print("Update the translation status to completed")
        # Update the translation status to completed
        self.update_translation_status(translation, TaskStatus.completed)

        # Update the project status to completed
        self.update_project(project, TaskStatus.completed)
        print("Finished")
        return True


service = ServiceHandler()