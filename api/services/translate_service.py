from api.services.type import TranscriptedSegment
import ctranslate2
from transformers import M2M100Tokenizer
import os

class TranslateService:
    MODEL_PATH = "./models/m2m100-int8"
    TOKENIZER_NAME = "facebook/m2m100_418M"

    def __init__(self):
        self._model: ctranslate2.Translator | None = None
        self._tokenizer: M2M100Tokenizer | None = None
        self.device = os.getenv("TRANSLATE_DEVICE", "cpu")
        self.compute_type = os.getenv("TRANSLATE_COMPUTE_TYPE", "int8")

    def get_model(self):
        if self._model is None:
            self._model = ctranslate2.Translator(self.MODEL_PATH, device=self.device, compute_type=self.compute_type)
        return self._model

    def get_tokenizer(self):
        if self._tokenizer is None:
            self._tokenizer = M2M100Tokenizer.from_pretrained(self.TOKENIZER_NAME)
        return self._tokenizer


    def translate(self, segments: list[TranscriptedSegment], source_lang: str, target_lang: str) -> list[TranscriptedSegment]:

        if not segments:
            return []
        model = self.get_model()
        tokenizer = self.get_tokenizer()
        assert tokenizer is not None and model is not None, "Tokenizer or model is not initialized(model: {}, tokenizer: {})".format(model, tokenizer)

        tokenizer.src_lang = source_lang
        source_tokens = [
            tokenizer.convert_ids_to_tokens(
                tokenizer.encode(text)
            )
            for text in [seg.text for seg in segments]
        ]

        translated = model.translate_batch(
            source_tokens,
            target_prefix=[
                [tokenizer.lang_code_to_token[target_lang]]
            ] * len(source_tokens),
            beam_size=4
        )

        translated_segments: list[TranscriptedSegment] = []
        
        for i, result in enumerate(translated):
            tokens = translated[i].hypotheses[0][1:]
            ids = tokenizer.convert_tokens_to_ids(tokens)
            text = tokenizer.decode(ids, skip_special_tokens=True)

            translated_segments.append(TranscriptedSegment(
                text=f"{text}",
                start=segments[i].start,
                end=segments[i].end,
                file_path=segments[i].file_path
            ))
        return translated_segments