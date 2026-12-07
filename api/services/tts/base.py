from api.services.type import AudioSegment, TranscriptedSegment

class BaseTextToSpeechService:

    def generate(self, segments: list[TranscriptedSegment], lang_code="f", speed: float = 1.0, save_folder: str | None = None) -> list[AudioSegment]:
        raise RuntimeError("Method not implemented")

    @staticmethod
    def get_segment_file(folder, start: float, end: float):
        return f"{folder}/seg_{start:.3f}_{end:.3f}.wav"