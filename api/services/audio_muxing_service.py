from api.config import config
from api.database.db import DB
from api.models.type import TranslationModel
from api.services.type import AudioSegment, TaskName, TaskStatus
import subprocess
import uuid
import datetime


class AudioMuxingService:
    def __init__(self):
        pass

    def mux_audio(self, segments: list[AudioSegment], video_path: str, output_file: str, original_volume:float=0.002):

        inputs:list[str] = ["-i", video_path]
        filters:list[str] = [f"[0:a]volume={original_volume}[original]"]

        for i, segment in enumerate(segments):
            inputs.extend(["-i", segment.audio_file])
            input_index = i + 1
            start_ms = segment.start * 1000
            filters.append(
                f"[{input_index}:a]"
                f"atrim=duration={segment.end - segment.start},"
                f"asetpts=PTS-STARTPTS,"
                f"adelay={start_ms}|{start_ms}"
                f"[a{i}]"
            )
        audio_inputs = "".join(
            f"[a{i}]" for i in range(len(segments))
        )
        filters.append(
            f"{audio_inputs}"
            f"amix=inputs={len(segments)}:"
            f"duration=longest:"
            f"normalize=0"
            f"[translated]"
        )
        filters.append(
            "[original][translated]"
            "amix=inputs=2:duration=longest:normalize=0"
            "[audio]"
        )

        filter_complex = ";".join(filters)
        
        command = [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex", filter_complex,
            "-map", "0:v:0",
            "-map", "[audio]",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            # "-shortest",
            "-movflags", "+faststart",
            "-t", str(max(s.end for s in segments)),
            output_file
        ]
        result = subprocess.run(command, check=True)
        return result.returncode == 0

