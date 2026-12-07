from voxcpm import VoxCPM
import soundfile as sf

model = VoxCPM.from_pretrained(
  "openbmb/VoxCPM2",
  load_denoiser=False,
)

text = "Здравствуйте! Сегодня прекрасная погода."
wav = model.generate(
    text=text,
    cfg_value=2.0,
    inference_timesteps=10,
    # seed=42,
)
sf.write("tests/assets/demo_vox_cpm2.wav", wav, model.tts_model.sample_rate)
print("saved: demo.wav")