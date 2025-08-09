
import sounddevice as sd
import soundfile as sf

def get_max_output_channels():
    devices = sd.query_devices()
    default_output = sd.default.device[1]
    if default_output is None:
        default_output = sd.default.device
    if isinstance(default_output, (list, tuple)):
        default_output = default_output[1] if len(default_output) > 1 else default_output[0]
    return devices[default_output]['max_output_channels']

def play_wav(file_path):
    data, fs = sf.read(file_path)
    max_channels = get_max_output_channels()
    if data.ndim == 1:
        channels = 1
    else:
        channels = data.shape[1]
    if max_channels < channels:
        if max_channels >= 2 and channels >= 2:
            print(f"当前输出设备仅支持 {max_channels} 声道，自动播放前两个声道（左前/右前）。")
            data = data[:, :2]
        else:
            print(f"当前输出设备仅支持 {max_channels} 声道，无法播放该测试音频。")
            return
    sd.play(data, fs)
    sd.wait()

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        play_wav(sys.argv[1])
    else:
        print("请提供要播放的WAV文件路径。")
