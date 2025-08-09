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

for i, ch in enumerate(channels):
    data = np.zeros((sample_rate * duration, len(channels)))
    sweep = sweep_wave(20, 20000, duration, sample_rate)
    data[:, i] = 0.5 * sweep
    sf.write(os.path.join(output_dir, f"Sweep-{ch.replace(' ', '_')}.wav"), data, sample_rate)

print("所有声道频率扫描测试音频已生成于 test_wavs 文件夹。")
