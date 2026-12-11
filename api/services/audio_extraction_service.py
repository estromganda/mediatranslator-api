import logging
from api.config.config import Config
import os
import subprocess
from api.database.db import DB
from api.services.type import Task, TaskName, TaskStatus, TranscriptSegment, Translation
from pathlib import Path
from demucs.api import Separator
from demucs.audio import save_audio
import torch

logger = logging.getLogger(__name__)

class AudioExtractionService:
    def __init__(self):
        self._separator: Separator|None = None


    def _get_separator(self):
        if self._separator is None:
            device = (
                "cuda" if torch.cuda.is_available()
                else "mps" if torch.backends.mps.is_available()
                else "cpu"
            )
            self._separator = Separator(
                model="htdemucs",
                device=device,
                shifts=1,
                split=True,
                overlap=0.25,
                progress=False
            )
        return self._separator

    def extract_audio(self, input_file: str, output_file) -> bool:

        filters = [
            "highpass=f=100", #filtre souffle de fond
            "afftdn=nf=-25", #filtre ronflement grave
            "equalizer=f=2500:t=q:w=1:g=3", # filtre voix peu claire
            "loudnorm" # filtre voix faible
        ]
        commande = [
            Config.ffmpeg, "-y", "-vn", 
            "-i", input_file,
            # "-af", ",".join(filters),
            "-c:a",  "libmp3lame", # Code
            "-b:a", "192k",
            output_file
        ]
        try:
            result = subprocess.run(
                commande, 
                check=True, 
                stdout=subprocess.PIPE,
                # stderr=subprocess.PIPE
            )
            return True
        except subprocess.CalledProcessError as e:
            print(f"Error audio extraction: {e}")
            return False


    def separate_audio(self, input_file: str, vocal_path: str, no_vocal_path: str|None) -> tuple[str, str|None]:
        """
            Return tuple(vocal_path, no_vocal_path)
        """

        # Initialiser Demucs
        separator = self._get_separator()

        # Séparer les sources
        origin, sources = separator.separate_audio_file(Path(input_file))

        # Récupérer les voix
        vocal = sources["vocals"]

        # Additionner les autres pistes
        no_vocal = None

        for name, source in sources.items():
            if name != "vocals":
                if no_vocal is None:
                    no_vocal = source.clone()
                else:
                    no_vocal += source

        # Paramètres d'export
        kwargs = {
            "samplerate": separator.samplerate,
            "clip": "rescale",
            "bits_per_sample": 16,
        }

        # Exporter les pistes
        save_audio(vocal, str(vocal_path), **kwargs)
        if no_vocal is not None and no_vocal_path is not None:
            save_audio(no_vocal, no_vocal_path, **kwargs)
        else:
            no_vocal_path = None

        return vocal_path, no_vocal_path


            

        
    def extract_chuncks(self, audio_file: str, segments: list[TranscriptSegment], folder:str) -> list[TranscriptSegment]:
        commands:list[list[str]] = []
        for i, seg in enumerate(segments):
            start = f"{seg.start:.3f}"
            end = f"{seg.end:.3f}"
            file = f"{folder}/seg_{start}_{end}.wav"
            if not os.path.exists(file):
                commands.append([
                    Config.ffmpeg,
                    "-y",
                    "-i", audio_file,
                    "-ss", start,
                    "-to", end,
                    "-c", "copy",
                    file
                ])
            segments[i].file_path = file
        process = [
            subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE,
                # stderr=subprocess.PIPE
            ) for cmd in commands
        ]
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
            subprocess.run(
                command, 
                stdout=subprocess.PIPE,
                # stderr=subprocess.PIPE, 
                check=True
            )
            return output_file
        except subprocess.SubprocessError as e:
            return None
                
    
        