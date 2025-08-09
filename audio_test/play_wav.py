import sounddevice as sd
import soundfile as sf

def get_max_output_channels():
    """Gets the maximum number of output channels for the default output device."""
    try:
        # sd.default.device is a list [input_device_id, output_device_id]
        device_idx = sd.default.device[1]
        device_info = sd.query_devices(device_idx)
        return device_info['max_output_channels']
    except Exception as e:
        print(f"无法确定默认输出设备声道数，将默认为2。错误: {e}")
        return 2 # Fallback to stereo

def play_wav(file_path):
    """
    Plays a WAV file, automatically handling channel mapping.
    If the file has more channels than the device supports, it truncates the audio data.
    """
    try:
        data, fs = sf.read(file_path, dtype='float32')
    except Exception as e:
        print(f"无法读取音频文件 {file_path}: {e}")
        return

    max_channels = get_max_output_channels()
    
    if data.ndim == 1:
        file_channels = 1
    else:
        file_channels = data.shape[1]

    # If the audio file has more channels than the device supports,
    # truncate the data to match the device's channel count.
    if file_channels > max_channels:
        print(f"警告：音频文件有 {file_channels} 个声道，但当前输出设备仅支持 {max_channels} 个声道。")
        print(f"将仅播放前 {max_channels} 个声道。")
        data = data[:, :max_channels]
        file_channels = max_channels

    # Create an explicit channel mapping
    # This tells the sound device to play channel `i` of the data on speaker `i+1`
    channel_mapping = [i + 1 for i in range(file_channels)]

    try:
        sd.play(data, fs, mapping=channel_mapping)
        sd.wait()
    except Exception as e:
        print(f"播放音频时出错: {e}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        play_wav(sys.argv[1])
    else:
        print("请提供要播放的WAV文件路径。")
