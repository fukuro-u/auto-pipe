import os, json, time
from dotenv import load_dotenv
from utils import compose_video, burn_subtitles_ffmpeg, make_thumbnail
from youtube_upload import get_service, upload_video

load_dotenv()

# cấu hình từ .env
DEFAULT_TITLE = os.getenv("DEFAULT_TITLE", "Tiêu đề")
DEFAULT_DESC = os.getenv("DEFAULT_DESC", "")
DEFAULT_TAGS = os.getenv("DEFAULT_TAGS", "").split(",") if os.getenv("DEFAULT_TAGS") else []
PRIVACY = os.getenv("PRIVACY_STATUS", "public")

# file paths
SOURCE = "source/original_video.mp4"
INTRO = "intro/intro.mp4"
LOGO = "logos/logo.png"
SRT_PATH = "output/subtitles.srt"
TTS_AUDIO = "output/tts_audio.mp3"
TMP_VIDEO = "output/tmp_compose.mp4"
FINAL_VIDEO = "output/final_render.mp4"

def main():
    os.makedirs("output/permissions", exist_ok=True)
    # 1) compose video with TTS audio
    tmp = compose_video(SOURCE, intro_video=INTRO, tts_audio=TTS_AUDIO, logo=LOGO, output_path=TMP_VIDEO)
    print("Video composed:", tmp)
    # 2) burn subtitles
    final = burn_subtitles_ffmpeg(tmp, SRT_PATH, FINAL_VIDEO)
    print("Burned subtitles video:", final)
    # 3) thumbnail
    from thumbnail import make_thumb
    thumb = make_thumb(DEFAULT_TITLE)
    print("Thumbnail created:", thumb)
    # 4) upload
    youtube = get_service(client_secrets_file=os.getenv("YOUTUBE_CLIENT_SECRETS", "client_secrets.json"))
    vid = upload_video(youtube, FINAL_VIDEO, DEFAULT_TITLE, DEFAULT_DESC, tags=DEFAULT_TAGS, thumbnail_path=thumb, privacy=PRIVACY)
    print("Uploaded, video id:", vid)
    # 5) ghi metadata + permission placeholder
    meta = {
        "video_id": vid,
        "title": DEFAULT_TITLE,
        "source": SOURCE,
        "time": time.time()
    }
    with open(f"output/permissions/meta_{vid}.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    with open(f"output/permissions/permission_doc.txt", "w", encoding="utf-8") as f:
        f.write("Chèn chứng cứ quyền sử dụng ở đây.\n")
    print("Permission placeholder saved.")

if __name__ == "__main__":
    main()
