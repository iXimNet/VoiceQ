import numpy as np
import soundfile as sf
import os

channels = [
    "Front Left", "Front Right", "Center", "LFE",
    "Surround Left", "Surround Right", "Rear Left", "Rear Right",
    "Top Front Left", "Top Front Right", "Top Rear Left", "Top Rear Right"
]

sample_rate = 48000
duration = 3  # 秒
tone_freq = 1000  # Hz
output_dir = os.path.join(os.path.dirname(__file__), '../test_wavs')
os.makedirs(output_dir, exist_ok=True)

for i, ch in enumerate(channels):
    data = np.zeros((sample_rate * duration, len(channels)))
    t = np.linspace(0, duration, sample_rate * duration, endpoint=False)
    data[:, i] = 0.5 * np.sin(2 * np.pi * tone_freq * t)
    sf.write(os.path.join(output_dir, f"{ch.replace(' ', '_')}_test.wav"), data, sample_rate)

print("所有声道测试音频已生成于 test_wavs 文件夹。")
