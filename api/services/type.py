from enum import StrEnum


class TaskStatus(StrEnum):
    padding = "padding"
    running = "running"
    stopped = "stopped"
    cancel = "canceled"
    failed = "failed"
    completed = "completed"

class TaskName(StrEnum):
    audioExtraction = "audio_extraction"
    speechToText = "speech_to_text"
    textToSpeech = "text_to_Speech"
    translating = "translating"
    audioMixing = "audio_mixing"

class WhisperVoice(StrEnum):
    ff_siwis="ff_siwis"


class SegmentWord:
    def __init__(self, start: float, end:float, text: str) -> None:
        self.start = start
        self.end = end
        self.text = text

class TranscriptSegment:
    def __init__(self, text: str, start: float, end: float, words: list[SegmentWord]=[], file_path:str|None=None):
        self.text = text
        self.start = start
        self.end = end
        self.file_path = file_path
        self.words = words


class AudioSegment:
    def __init__(self, audio_file: str, start: float, end: float):
        self.audio_file = audio_file
        self.start = start
        self.end = end


class Project:
    def __init__(self, id: str, source_file: str, uuid: str, source_lang:str, status:str=TaskStatus.padding, created_at: str|None=None, updated_at: str|None=None):
        self.id = id
        self.source_file = source_file
        self.source_lang = source_lang
        self.uuid = uuid
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at
        self.translations: list[Translation] = []

    @staticmethod
    def from_dict(attr: dict):
        return Project(
            id=attr["id"],
            uuid=attr["uuid"],
            source_file=attr["source_file"],
            source_lang=attr["source_lang"],
            created_at=attr["created_at"],
            updated_at=attr["updated_at"]
        )


class Translation:
    def __init__(self, id: str, project_id: str, target_lang: str, uuid: str, status: str, created_at: str, updated_at: str):
        self.id = id
        self.project_id = project_id
        self.target_lang = target_lang
        self.uuid = uuid
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at
        self.tasks: list[Task] = []

class Task:
    def __init__(self, id: str, translation_id: str, name: str, status: str, created_at: str, updated_at: str):
        self.id = id
        self.translation_id = translation_id
        self.name = name
        self.status = status
        self.created_at = created_at
        self.updated_at = updated_at

    @staticmethod
    def from_dict(attr: dict):
        return Task(
            id=attr["id"],
            translation_id=attr["translation_id"],
            name=attr["name"],
            status=attr["status"],
            created_at=attr["created_at"],
            updated_at=attr["updated_at"]
        )



SPEAKER_LANG_MAPPING = { 
    "a": [ "af_alloy", "af_aoede", "af_bella", "af_heart", "af_jessica", "af_kore", "af_nicole", "af_nova", "af_river", "af_sarah", "af_sky", "am_adam", "am_echo", "am_eric", "am_fenrir", "am_liam", "am_michael", "am_onyx", "am_puck", "am_santa" ], 
    "b": [ "bf_alice", "bf_emma", "bf_isabella", "bf_lily", "bm_daniel", "bm_fable", "bm_george", "bm_lewis" ], 
    "e": ["ef_dora", "em_alex", "em_santa"], 
    "f": ["ff_siwis"], 
    "h": ["hf_alpha", "hf_beta", "hm_omega", "hm_psi"], 
    "i": ["if_sara", "im_nicola"], 
    "j": [ "jf_alpha", "jf_gongitsune", "jf_nezumi", "jf_tebukuro", "jm_kumo" ], 
    "p": ["pf_dora", "pm_alex", "pm_santa"], 
    "z": [ "zf_xiaobei", "zf_xiaoni", "zf_xiaoxiao", "zf_xiaoyi", "zm_yunjian", "zm_yunxi", "zm_yunxia", "zm_yunyang" ] 
}
