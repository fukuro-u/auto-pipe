import os, json, time
from dotenv import load_dotenv
from utils import (
    make_tts_gtts, make_tts_gcloud,
    create_srt_from_blocks, compose_video, burn_subtitles_ffmpeg, make_thumbnail
)
from youtube_upload import get_service, upload_video

load_dotenv()

# Cấu hình từ .env
TTS_MODE = os.getenv("TTS_MODE", "gtts").lower()
GOOGLE_CREDS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "google_credentials.json")
THUMB_FONT_PATH = os.getenv("THUMB_TITLE_FONT_PATH", None)
THUMB_OUTPUT = os.getenv("THUMB_OUTPUT", "output/thumbnail.jpg")
DEFAULT_TITLE = os.getenv("DEFAULT_TITLE", "Tiêu đề")
DEFAULT_DESC = os.getenv("DEFAULT_DESC", "Mô tả")
DEFAULT_TAGS = os.getenv("DEFAULT_TAGS", "").split(",") if os.getenv("DEFAULT_TAGS") else []
PRIVACY = os.getenv("PRIVACY_STATUS", "public")

# File nguồn / intro / logo
SOURCE_VIDEO = "source/my_source.mp4"
INTRO_VIDEO = "intro/intro.mp4"
LOGO = "logos/logo.png"

OUTPUT_DIR = "output"
TMP_VIDEO = os.path.join(OUTPUT_DIR, "tmp_compose.mp4")
FINAL_VIDEO = os.path.join(OUTPUT_DIR, "final_render.mp4")
TTS_FILE = os.path.join(OUTPUT_DIR, "tts.mp3")
SRT_PATH = os.path.join(OUTPUT_DIR, "subtitles.srt")

def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "permissions"), exist_ok=True)

    # (1) TTS
    text_to_read = "Xin chào! Đây là phần lồng tiếng tự động cho video này."
    if TTS_MODE == "gcloud":
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GOOGLE_CREDS
        make_tts_gcloud(text_to_read, TTS_FILE)
    else:
        make_tts_gtts(text_to_read, TTS_FILE)
    print("TTS done:", TTS_FILE)

    # (2) Compose video
    composed = compose_video(SOURCE_VIDEO, intro_video=INTRO_VIDEO, tts_audio=TTS_FILE, logo=LOGO, output_path=TMP_VIDEO)
    print("Composed video:", composed)

    # (3) Tạo SRT (bạn có thể tùy biến block tự động hoặc load từ file)
    blocks = [
        (0, 4, "Xin chào, chào mừng bạn đến với video này."),
        (4, 10, "Tiếp theo chúng ta sẽ nghe câu chuyện..."),
    ]
    create_srt_from_blocks(blocks, SRT_PATH)
    print("SRT file:", SRT_PATH)

    # (4) Burn-in subtitle (nếu muốn)
    burn_subtitles_ffmpeg(composed, SRT_PATH, FINAL_VIDEO)
    print("Final video with subtitle:", FINAL_VIDEO)

    # (5) Tạo thumbnail tự động
    thumb_title = DEFAULT_TITLE
    make_thumbnail(thumb_title, THUMB_OUTPUT, font_path=THUMB_FONT_PATH, width=1280, height=720)
    print("Thumbnail created:", THUMB_OUTPUT)

    # (6) Upload lên YouTube
    youtube = get_service(client_secrets_file=os.getenv("YOUTUBE_CLIENT_SECRETS", "client_secrets.json"))
    video_id = upload_video(youtube, FINAL_VIDEO, DEFAULT_TITLE, DEFAULT_DESC, tags=DEFAULT_TAGS, thumbnail_path=THUMB_OUTPUT, privacy=PRIVACY)
    print("Uploaded video ID:", video_id)

    # (7) Ghi metadata + permission
    meta = {
        "video_id": video_id,
        "title": DEFAULT_TITLE,
        "description": DEFAULT_DESC,
        "source_file": SOURCE_VIDEO,
        "timestamp": time.time()
    }
    meta_path = os.path.join(OUTPUT_DIR, f"meta_{video_id}.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)
    print("Saved meta:", meta_path)

    # Bạn cần lưu chứng cứ quyền trong output/permissions/
    # Ví dụ bạn có email trong file permission_doc.txt
    perm_path = os.path.join(OUTPUT_DIR, "permissions", "permission_doc.txt")
    with open(perm_path, "w", encoding="utf-8") as f:
        f.write("Bạn cần chèn chứng cứ quyền sử dụng ở đây.\n")
    print("Permission placeholder saved:", perm_path)

if __name__ == "__main__":
    main()
