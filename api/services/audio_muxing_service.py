from api.config import config
from api.database.db import DB
from api.services.type import AudioSegment, TaskName, TaskStatus
import subprocess
import uuid
import datetime


class AudioMuxingService:
    def __init__(self):
        pass

    def mux_audio(self, segments: list[AudioSegment], video_path: str, output_file: str, noise_file:str|None=None, noise_volume: float=0.3):

        inputs:list[str] = ["-i", video_path]
        filters:list[str] = []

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
        
        mix_streams = "[original][translated]"
        mix_count = 2
        if noise_file is not None:
            filters.append(
                f"{audio_inputs}"
                f"amix=inputs={len(segments)}:"
                f"duration=longest:"
                f"normalize=0"
                f"[translated]"
            )
            noise_index = len(segments) + 1
            inputs.extend(["-i", noise_file])
            filters.append(f"[{noise_index}:a]volume={noise_volume}[noise]")
            filters.append(
                "[translated][noise]"
                "amix=inputs=2:duration=longest:normalize=0"
                "[audio]"
            )
        else:
            filters.append(
                f"{audio_inputs}"
                f"amix=inputs={len(segments)}:"
                f"duration=longest:"
                f"normalize=0"
                f"[audio]"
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
            "-movflags", "+faststart",
            "-t", str(max(s.end for s in segments)),
            output_file
        ]

        result = subprocess.run(command, check=True)
        return result.returncode == 0

