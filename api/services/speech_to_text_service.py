
import json

from faster_whisper import WhisperModel
from api.models.type import TranslationModel
from api.services.type import TaskName, TaskStatus, TranscriptedSegment, Translation
from api.database.db import DB
import uuid
import os


class SpeechToTextService:
    def __init__(self):
        self._model: WhisperModel|None = None
        self.model_name = os.getenv("SPEECH_TO_TEXT_MODEL_NAME", "small")
        self.device = os.getenv("SPEECH_TO_TEXT_DEVICE", "cpu")
        self.compute_type = os.getenv("SPEECH_TO_TEXT_COMPUTE_TYPE", "int8")

    def get_model(self):
        if self._model is None:
            self._model = WhisperModel(self.model_name, device=self.device, compute_type=self.compute_type)
        return self._model


    def transcribe(self, audio_file_path: str, translation: Translation) -> list[TranscriptedSegment]:
        model = self.get_model()
        segments, info = model.transcribe(
            audio_file_path, 
            language=None,
            task="transcribe",
            beam_size=5,
            best_of=5,
        )
        lines = []
        transcripted_segments = []
        for segment in segments:
            lines.append({
                "start": segment.start,
                "end": segment.end,
                "text": segment.text,
                # "words": [
                #     {"start": word.start, "end": word.end, "text": word.word} 
                #     for word in (segment.words if segment.words is not None else [])
                # ]
            })
            transcripted_segments.append(TranscriptedSegment(
                text=segment.text,
                start=segment.start,
                end=segment.end
            ))
        
        return transcripted_segments
