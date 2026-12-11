
import json

from faster_whisper import WhisperModel
from api.services.type import SegmentWord, TranscriptSegment
from api.database.db import DB
import os
from api.config.config import Config


class SpeechToTextService:
    def __init__(self):
        self._model: WhisperModel|None = None
        self.model_name = os.getenv("WHISPER_MODEL", "medium")
        self.device = os.getenv("TTS_DEVICE", "cpu")
        self.compute_type = Config.tts_compute_type

    def get_model(self):
        if self._model is None:
            self._model = WhisperModel(self.model_name, device=self.device, compute_type=self.compute_type)
        return self._model


    def transcribe(self, audio_file_path: str, language:str|None=None) -> list[TranscriptSegment]:
        model = self.get_model()
        segments, info = model.transcribe(
            audio_file_path, 
            language=language,
            task="transcribe",
            beam_size=5,
            best_of=5,
            word_timestamps=True
        )
        transcripted_segments = []
        for segment in segments:
            transcripted_segments.append(TranscriptSegment(
                text=segment.text,
                start=segment.start,
                end=segment.end,
                words=[
                    SegmentWord(
                        start= word.start,
                        end= word.end,
                        text= word.word
                    ) 
                    for word in (segment.words if segment.words is not None else [])
                ]
            ))
        
        return transcripted_segments
