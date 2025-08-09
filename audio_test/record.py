import sounddevice as sd
import numpy as np

def record_audio(duration=3, fs=48000):
    print("正在录音...")
    audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
    sd.wait()
    print("录音结束。")
    return np.squeeze(audio)

if __name__ == "__main__":
    audio = record_audio()
    import soundfile as sf
    sf.write("mic_record.wav", audio, 48000)
    print("录音文件已保存为 mic_record.wav")
