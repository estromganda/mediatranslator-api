from api.services.type import TranscriptSegment
import ctranslate2
from transformers import AutoTokenizer
from api.config.config import Config
import os


class TranslateService:

    def __init__(self):
        self._model: ctranslate2.Translator | None = None
        self._tokenizers: dict[str, AutoTokenizer] = {}
        self.device = Config.translator_device
        self.compute_type = Config.translator_compute_type
        self.tokeniser_name = Config.transtator_tokenizer
        self._model_name = Config.transtator_model_path
        

    def get_model(self):
        if self._model is None:
            self._model = ctranslate2.Translator(self._model_name, device=self.device)
        return self._model

    def get_tokenizer(self, src_lang: str):
        if not src_lang in self._tokenizers.keys():
            self._tokenizers[src_lang] = AutoTokenizer.from_pretrained(Config.transtator_tokenizer, src_lang=src_lang)
        return self._tokenizers[src_lang]


    def translate(self, segments: list[TranscriptSegment], source_lang: str, target_lang: str) -> list[TranscriptSegment]:

        if not segments:
            return []
        model = self.get_model()
        tokenizer = self.get_tokenizer(src_lang=source_lang)
        assert tokenizer is not None and model is not None, "Tokenizer or model is not initialized(model: {}, tokenizer: {})".format(model, tokenizer)

        source_tokens = [
            tokenizer.convert_ids_to_tokens( # type: ignore
                tokenizer.encode(text) # type: ignore
            )
            for text in [seg.text for seg in segments]
        ]

        translated = model.translate_batch(
            source_tokens,
            target_prefix=[
                [tokenizer.lang_code_to_token[target_lang]] # type: ignore
            ] * len(source_tokens),
            beam_size=4
        )

        translated_segments: list[TranscriptSegment] = []
        
        for i, _ in enumerate(translated):
            tokens = translated[i].hypotheses[0][1:]
            ids = tokenizer.convert_tokens_to_ids(tokens) # type: ignore
            text = tokenizer.decode(ids, skip_special_tokens=True) # type: ignore

            translated_segments.append(TranscriptSegment(
                text=f"{text}",
                start=segments[i].start,
                end=segments[i].end,
                file_path=segments[i].file_path
            ))
        return translated_segments