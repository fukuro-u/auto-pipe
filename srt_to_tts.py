import os
from dotenv import load_dotenv
from utils import load_srt
from gtts import gTTS
# nếu dùng Google Cloud TTS, import tương ứng

load_dotenv()

TTS_MODE = os.getenv("TTS_MODE", "gtts").lower()

def tts_from_srt(srt_path, out_audio_path):
    blocks = load_srt(srt_path)
    # ghép từng block thành một text dài với pause tương ứng
    # đơn giản: nối text với khoảng lặng giữa các block
    # đây là cách đơn giản, bạn có thể cải thiện để giữ nhịp tự nhiên
    full_text = ""
    for idx, start, end, text in blocks:
        full_text += text.strip() + " "
    # dùng TTS để tạo file mp3
    if TTS_MODE == "gtts":
        tts = gTTS(text=full_text, lang="vi")
        tts.save(out_audio_path)
    else:
        # nếu bạn code Google Cloud TTS, đặt đoạn gọi ở đây
        from google.cloud import texttospeech
        client = texttospeech.TextToSpeechClient()
        input_text = texttospeech.SynthesisInput(text=full_text)
        voice = texttospeech.VoiceSelectionParams(language_code="vi-VN", name="vi-VN-Wavenet-A")
        audio_config = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3)
        response = client.synthesize_speech(input=input_text, voice=voice, audio_config=audio_config)
        with open(out_audio_path, "wb") as f:
            f.write(response.audio_content)

if __name__ == "__main__":
    srt = "output/subtitles.srt"
    outfile = "output/tts_audio.mp3"
    os.makedirs(os.path.dirname(outfile), exist_ok=True)
    tts_from_srt(srt, outfile)
    print("TTS audio generated:", outfile)
