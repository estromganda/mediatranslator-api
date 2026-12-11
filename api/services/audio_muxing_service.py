from api.config import config
from api.database.db import DB
from api.services.type import AudioSegment, TaskName, TaskStatus
import subprocess
import uuid
import datetime


class AudioMuxingService:
    def __init__(self):
        pass

    def mux_audio(self, segments: list[AudioSegment], video_path: str, output_file: str, subtitle_file: str|None=None, no_vocal_file:str|None=None):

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
        
        if no_vocal_file is not None:
            filters.append(
                f"{audio_inputs}"
                f"amix=inputs={len(segments)}:"
                f"duration=longest:"
                f"normalize=0"
                f"[translated]"
            )
            no_vocal_index = len(segments) + 1
            inputs.extend(["-i", no_vocal_file])
            
            filters.append(
                f"[{no_vocal_index}:a]"
                f"aresample=async=1"
                f"[novocal]"
            )

            filters.append(
                "[translated][novocal]"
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

        subtitle_index = None
        subtitle_input = []
        if subtitle_file is not None:
            subtitle_index = len(inputs) // 2
            inputs.extend([
                "-i", subtitle_file
            ])
            subtitle_input = [
                "-map", f"{subtitle_index}:0",
                "-c:s", "mov_text"
            ]

        filter_complex = ";".join(filters)
        command = [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex", filter_complex,
            "-map", "0:v:0",
            "-map", "[audio]",
            *subtitle_input,
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", "192k",
            "-movflags", "+faststart",
            "-t", str(max(s.end for s in segments)),
            output_file
        ]

        result = subprocess.run(command, check=True)
        return result.returncode == 0

