import numpy as np
import soundfile as sf
import os

def sweep_wave(start_freq, end_freq, duration, sample_rate):
    t = np.linspace(0, duration, int(sample_rate * duration), endpoint=False)
    k = (end_freq - start_freq) / duration
    sweep = np.sin(2 * np.pi * (start_freq * t + 0.5 * k * t**2))
    return sweep

channels = [
    "Front Left", "Front Right", "Center", "LFE",
    "Surround Left", "Surround Right", "Rear Left", "Rear Right",
    "Top Front Left", "Top Front Right", "Top Rear Left", "Top Rear Right"
]

sample_rate = 48000
duration = 10  # 秒
output_dir = os.path.join(os.path.dirname(__file__), '../test_wavs')
os.makedirs(output_dir, exist_ok=True)

data = np.zeros((sample_rate * duration, len(channels)))
sweep = sweep_wave(120, 20, duration, sample_rate)
data[:, 3] = 0.5 * sweep  # LFE声道
sf.write(os.path.join(output_dir, "LFE_Sweep.wav"), data, sample_rate)

print("LFE低频测试音频已生成于 test_wavs 文件夹。")
