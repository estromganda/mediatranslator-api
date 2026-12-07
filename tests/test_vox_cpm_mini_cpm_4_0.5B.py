from voxcpm import VoxCPM
import soundfile as sf

model_name = "openbmb/MiniCPM4-0.5B"
model = VoxCPM.from_pretrained(
  model_name,
  load_denoiser=False,
)

wav = model.generate(
    text="VoxCPM1.5 is the current recommended release for realistic multilingual speech synthesis.",
    cfg_value=2.0,
    inference_timesteps=10,
    # seed=42,
)
sf.write("tests/assets/demo_vox_cpm4_mini_cpm4_0.5B.wav", wav, model.tts_model.sample_rate)
print("saved: demo.wav")