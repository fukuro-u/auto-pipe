import os
import whisper
from utils import extract_audio_ffmpeg

def transcribe_to_srt(video_path, srt_out_path, temp_audio="output/tmp_audio.wav"):
    # bước 1: trích xuất audio
    extract_audio_ffmpeg(video_path, temp_audio)
    # bước 2: load model whisper
    model = whisper.load_model("base")  # bạn có thể chọn tiny, small, base, medium, large
    result = model.transcribe(temp_audio, verbose=False, word_timestamps=False, )  
    # result có key "segments": mỗi segment có start, end, text
    segments = result.get("segments", [])
    # bước 3: ghi file .srt
    with open(srt_out_path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(segments, start=1):
            start = seg["start"]
            end = seg["end"]
            text = seg["text"]
            # format thời gian hh:mm:ss,ms
            def fmt_time(sec):
                h = int(sec // 3600)
                m = int((sec % 3600) // 60)
                s = int(sec % 60)
                ms = int((sec - int(sec)) * 1000)
                return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
            f.write(f"{i}\n")
            f.write(f"{fmt_time(start)} --> {fmt_time(end)}\n")
            f.write(text.strip() + "\n\n")

if __name__ == "__main__":
    video = "source/original_video.mp4"
    srt_out = "output/subtitles.srt"
    os.makedirs(os.path.dirname(srt_out), exist_ok=True)
    transcribe_to_srt(video, srt_out)
    print("SRT generated:", srt_out)
