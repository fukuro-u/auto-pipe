import os
import subprocess
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip, ImageClip
from PIL import Image, ImageDraw, ImageFont
from pydub import AudioSegment

def extract_audio_ffmpeg(video_path, out_audio_path, sample_rate=16000):
    """Trích xuất audio từ video, dạng WAV mono 16k (thường tốt cho STT)."""
    cmd = [
        "ffmpeg", "-y", "-i", video_path,
        "-ac", "1", "-ar", str(sample_rate), out_audio_path
    ]
    subprocess.check_call(cmd)
    return out_audio_path

def load_srt(srt_path):
    """Đọc file .srt, trả về danh sách các block: (index, start_sec, end_sec, text)"""
    blocks = []
    with open(srt_path, "r", encoding="utf-8") as f:
        content = f.read().strip().split("\n\n")
    for block in content:
        parts = block.split("\n")
        if len(parts) >= 3:
            idx = parts[0].strip()
            times = parts[1].strip()
            text = " ".join(parts[2:])
            # parse times "hh:mm:ss,ms --> hh:mm:ss,ms"
            start, end = times.split(" --> ")
            def to_sec(ts):
                h, m, rest = ts.split(":")
                s, ms = rest.split(",")
                return int(h)*3600 + int(m)*60 + int(s) + int(ms)/1000.0
            start_sec = to_sec(start)
            end_sec = to_sec(end)
            blocks.append((idx, start_sec, end_sec, text))
    return blocks

def make_thumbnail(text_title, out_path, width=1280, height=720,
                   font_path=None, font_size=60, bg_color=(255,255,255), text_color=(0,0,0)):
    """Tạo thumbnail tự động, đặt text_title giữa hình."""
    img = Image.new("RGB", (width, height), color=bg_color)
    draw = ImageDraw.Draw(img)
    if font_path and os.path.exists(font_path):
        font = ImageFont.truetype(font_path, font_size)
    else:
        font = ImageFont.load_default()
    w, h = draw.textsize(text_title, font=font)
    pos = ((width - w)//2, (height - h)//2)
    draw.text(pos, text_title, fill=text_color, font=font)
    img.save(out_path)
    return out_path

def compose_video(source_video, intro_video=None, tts_audio=None, logo=None, output_path="output/tmp_compose.mp4"):
    clips = []
    if intro_video and os.path.exists(intro_video):
        clips.append(VideoFileClip(intro_video))
    main = VideoFileClip(source_video)
    clips.append(main)
    final = concatenate_videoclips(clips, method="compose")
    if tts_audio and os.path.exists(tts_audio):
        voice = AudioFileClip(tts_audio)
        # nếu voice ngắn hơn video, loop hoặc cắt
        if voice.duration < final.duration:
            times = int(final.duration // voice.duration) + 1
            voice = concatenate_videoclips([voice.set_duration(voice.duration)] * times).set_duration(final.duration)
        else:
            voice = voice.set_duration(final.duration)
        final = final.set_audio(voice)
    if logo and os.path.exists(logo):
        logo_clip = (ImageClip(logo)
                     .set_duration(final.duration)
                     .resize(width=120)
                     .set_pos(("right","top")))
        final = CompositeVideoClip([final, logo_clip])
    final.write_videofile(output_path, codec="libx264", audio_codec="aac", threads=4, preset="medium")
    return output_path

def burn_subtitles_ffmpeg(input_video, srt_file, out_video):
    cmd = [
        "ffmpeg", "-y", "-i", input_video,
        "-vf", f"subtitles={srt_file}:force_style='FontName=Arial,FontSize=28'",
        "-c:a", "copy", out_video
    ]
    subprocess.check_call(cmd)
    return out_video
