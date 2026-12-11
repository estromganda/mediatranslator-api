from kokoro import KPipeline, KModel
import soundfile as sf
import torch
from api.services.type import AudioSegment, TranscriptSegment
from api.services.tts.base import BaseTextToSpeechService


class KokoroService(BaseTextToSpeechService):
    def __init__(self, repo_id: str = "hexgrad/Kokoro-82M"):
        self.repo_id = repo_id
        self._model: KModel | None = None
        self._pipeline: KPipeline | None = None

    def get_model(self):
        if self._model is None:
            self._model = KModel(repo_id=self.repo_id).to("cpu")
        return self._model

    def get_pipeline(self, lang_code:str):
        if self._pipeline is None:
            model = self.get_model()
            self._pipeline = KPipeline(lang_code=lang_code, repo_id=self.repo_id, model=model)
        return self._pipeline


    def generate_audio(self, segments: list[TranscriptSegment], reference_segements: list[TranscriptSegment] | None=None, lang_code="f", speed: float = 1.0, save_folder: str | None = None) -> list[AudioSegment]:
        pipeline = self.get_pipeline(lang_code)
        generator = pipeline(
            [segment.text for segment in segments],
            voice="am_michael",
            # voice="ff_siwis",
            speed=speed
        )
        ls_audio_segments: list[AudioSegment] = []
        if save_folder is not None:
            for i, (gs, ps, audio) in enumerate(generator):
                if not isinstance(audio, torch.Tensor):
                    raise TypeError("Generated audio must be a torch.Tensor")
                file_name = self.get_segment_file(folder=save_folder, start=ls_audio_segments[i].start, end=ls_audio_segments[i].end)
                sf.write(
                    file_name,
                    audio.detach().cpu().numpy(),
                    24000
                )
                ls_audio_segments.append(AudioSegment(
                    audio_file=file_name,
                    start=segments[i].start,
                    end=segments[i].end
                ))
        return ls_audio_segments

