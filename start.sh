#/usr/bin/sh
sudo apt update && sudo apt install -y ffmpeg

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
