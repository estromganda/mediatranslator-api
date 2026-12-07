import logging
from api.config import config
import os
import subprocess
from api.database.db import DB
from api.services.type import Task, TaskName, TaskStatus, TranscriptedSegment, Translation
import uuid

logger = logging.getLogger(__name__)

class AudioExtractionService:
    def __init__(self):
        pass

    def extract_audio(self, input_file: str, output_file) -> bool:
        
        commande = [
            config.ffmpeg, "-y", "-vn", "-i", input_file, output_file
        ]
        try:
            result = subprocess.run(
                commande, 
                check=True, 
                # stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error: {e}")
            return False

        
    def extract_chuncks(self, audio_file: str, segments: list[TranscriptedSegment], folder:str) -> list[TranscriptedSegment]:
        commands:list[list[str]] = []
        for i, seg in enumerate(segments):
            start = f"{seg.start:.3f}"
            end = f"{seg.end:.3f}"
            file = f"{folder}/seg_{start}_{end}.wav"
            if not os.path.exists(file):
                commands.append([
                    config.ffmpeg,
                    "-y",
                    "-i", audio_file,
                    "-ss", start,
                    "-to", end,
                    "-c", "copy",
                    file
                ])
            segments[i].file_path = file
        process = [subprocess.Popen(cmd) for cmd in commands]
        for p in process:
            p.wait()
        return segments

    def extract_noise(
        self,
        source_file: str,
        output_file: str,
        noise_reduction: float = 12.0,
        noise_floor: float = -50.0,
    ) -> str|None:
        command = [
            "ffmpeg",
            "-y",
            "-i", source_file,
            "-vn",
            "-af", f"afftdn=nr={noise_reduction}:nf={noise_floor}:om=n",
            output_file,
        ]

        try:
            subprocess.run(command, check=True)
            return output_file
        except subprocess.SubprocessError as e:
            return None
                
    
        