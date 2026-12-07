from voxcpm import VoxCPM
import soundfile as sf

model = VoxCPM.from_pretrained(
  "openbmb/VoxCPM1.5",
  load_denoiser=False,
)

text = "Здравствуйте! Сегодня прекрасная погода."
wav = model.generate(
    text=text,
    cfg_value=2.0,
    inference_timesteps=10,
    # seed=42,
)
sf.write("tests/assets/demo_vox_cpm_cmp1.5.wav", wav, model.tts_model.sample_rate)
print("saved: demo.wav")