import numpy as np
import soundfile as sf
import os

def pink_noise(N):
    # Voss-McCartney algorithm
    n_rows = 16
    n_cols = N
    array = np.random.randn(n_rows, n_cols)
    array = np.cumsum(array, axis=1)
    pink = np.sum(array, axis=0)
    pink = pink / np.max(np.abs(pink))
    return pink

channels = [
    "Front Left", "Front Right", "Center", "LFE",
    "Surround Left", "Surround Right", "Rear Left", "Rear Right",
    "Top Front Left", "Top Front Right", "Top Rear Left", "Top Rear Right"
]

sample_rate = 48000
duration = 8  # 秒
output_dir = os.path.join(os.path.dirname(__file__), '../test_wavs')
os.makedirs(output_dir, exist_ok=True)

for i, ch in enumerate(channels):
    data = np.zeros((sample_rate * duration, len(channels)))
    pink = pink_noise(sample_rate * duration)
    data[:, i] = 0.5 * pink
    sf.write(os.path.join(output_dir, f"PinkNoise-{ch.replace(' ', '_')}.wav"), data, sample_rate)

print("所有声道粉红噪声测试音频已生成于 test_wavs 文件夹。")
