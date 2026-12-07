import api.config.config as config
from kokoro import KPipeline, KModel
import soundfile as sf
import torch
from api.services.type import AudioSegment, TranscriptedSegment
from api.services.tts.base import BaseTextToSpeechService
from voxcpm import VoxCPM
import os



class VoxCpmService(BaseTextToSpeechService):
    def __init__(self):
        self._model: VoxCPM | None = None
        self._pipeline: KPipeline | None = None

    def get_model(self):
        if self._model is None:
            self._model = VoxCPM.from_pretrained(
                config.cpm_model,
                load_denoiser=False,
            )
        return self._model


    def generate(self, segments: list[TranscriptedSegment], lang_code="f", speed: float = 1.0, save_folder: str | None = None) -> list[AudioSegment]:
        if not segments:
            return []
        ls_audio_segments: list[AudioSegment] = []
        model = self.get_model()
        for i, seg in enumerate(segments):
            file_name = self.get_segment_file(folder=save_folder, start=seg.start, end=seg.end)
            # reference_wav_path
            wav = model.generate(
                text= seg.text,
                cfg_value=2.0,
                inference_timesteps=10,
                reference_wav_path=seg.file_path,
                # prompt_wav_path=file_name,
            )
            sf.write(file_name, wav, model.tts_model.sample_rate)
            ls_audio_segments.append(AudioSegment(
                audio_file=file_name,
                start=segments[i].start,
                end=segments[i].end
            ))
        return ls_audio_segments

