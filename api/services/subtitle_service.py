from api.services.type import TranscriptSegment

class SubTitleService:

    @staticmethod
    def format_timestamp(seconds: float) -> str:
        milliseconds = round(seconds * 1000)

        hours = milliseconds // 3_600_000
        milliseconds %= 3_600_000

        minutes = milliseconds // 60_000
        milliseconds %= 60_000

        secs = milliseconds // 1000
        milliseconds %= 1000

        return f"{hours:02}:{minutes:02}:{secs:02},{milliseconds:03}"



    def generate_srt(self, segments: list[TranscriptSegment], output_file: str):
        with open(output_file, "w", encoding="utf-8") as file:
            for index, seg in enumerate(segments, start=1):

                start_time = self.format_timestamp(seg.start)
                end_time = self.format_timestamp(seg.end)

                file.write(f"{index}\n")
                file.write(f"{start_time} --> {end_time}\n")
                file.write(f"{seg.text.strip()}\n\n")
