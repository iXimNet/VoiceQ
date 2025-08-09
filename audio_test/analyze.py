import numpy as np
import matplotlib.pyplot as plt
from scipy.fft import fft

def analyze_spectrum(audio, fs=48000):
    N = len(audio)
    yf = fft(audio)
    xf = np.linspace(0.0, fs/2, N//2)
    plt.plot(xf, 2.0/N * np.abs(yf[:N//2]))
    plt.title("频谱分析")
    plt.xlabel("频率 (Hz)")
    plt.ylabel("幅值")
    plt.show()

def calc_thd(audio, fs=48000, tone_freq=1000):
    N = len(audio)
    yf = fft(audio)
    freqs = np.fft.fftfreq(N, 1/fs)
    idx = np.argmax(np.abs(yf))
    fundamental = np.abs(yf[idx])
    harmonics = [np.abs(yf[np.argmin(np.abs(freqs - (tone_freq * n)))]) for n in range(2, 6)]
    thd = np.sqrt(sum([h**2 for h in harmonics])) / fundamental
    return thd

if __name__ == "__main__":
    import soundfile as sf
    audio, fs = sf.read("mic_record.wav")
    analyze_spectrum(audio, fs)
    thd = calc_thd(audio, fs)
    print(f"总谐波失真(THD)：{thd:.4f}")
