from utils import make_thumbnail
import os
from dotenv import load_dotenv

load_dotenv()
THUMB_OUTPUT = os.getenv("THUMB_OUTPUT", "output/thumbnail.jpg")

def make_thumb(title=None):
    if title is None:
        title = "Video Title"
    font = os.getenv("THUMB_TITLE_FONT_PATH", None)
    return make_thumbnail(title, THUMB_OUTPUT, font_path=font)

if __name__ == "__main__":
    make_thumb("Tiêu đề ví dụ")
    print("Thumbnail:", THUMB_OUTPUT)
