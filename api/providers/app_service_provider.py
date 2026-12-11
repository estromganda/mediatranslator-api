from api.config.config import Config
from api.services.audio_extraction_service import AudioExtractionService
from api.services.speech_to_text_service import SpeechToTextService
from api.services.tts.base import BaseTextToSpeechService
from api.services.translate_service import TranslateService
from api.services.audio_muxing_service import AudioMuxingService
from api.services.tts.kokoro_service import KokoroService
from api.services.tts.vox_cpm_service import VoxCpmService
from api.services.subtitle_service import SubTitleService

class AppServiceProvider:
    def __init__(self): 
        self.service = {}

    @property
    def text_to_speech_service(self) -> BaseTextToSpeechService:
        if "text_to_speech" not in self.service:
            if Config.tts_model == "kokoro":
                self.service["text_to_speech"] = KokoroService()
            else:
                self.service["text_to_speech"] = VoxCpmService()
        return self.service["text_to_speech"]

    @property
    def audio_extraction_service(self) -> AudioExtractionService:
        if "audio_extraction" not in self.service:
            self.service["audio_extraction"] = AudioExtractionService()
        return self.service["audio_extraction"]

    @property
    def speech_to_text_service(self) -> SpeechToTextService:
        if "speech_to_text" not in self.service:
            self.service["speech_to_text"] = SpeechToTextService()
        return self.service["speech_to_text"]

    @property
    def translate_service(self) -> TranslateService:
        if "translate" not in self.service:
            self.service["translate"] = TranslateService()
        return self.service["translate"]

    @property
    def audio_muxing_service(self) -> AudioMuxingService:
        if "audio_muxing" not in self.service:
            self.service["audio_muxing"] = AudioMuxingService()
        return self.service["audio_muxing"]

    @property
    def subtile_service(self) -> SubTitleService:
        if "subtile_service" not in self.service:
            self.service["subtile_service"] = SubTitleService()
        return self.service["subtile_service"]
    

app_service_provider = AppServiceProvider()