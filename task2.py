from google import genai
import requests
from bs4 import BeautifulSoup
from gtts import gTTS
from PIL import Image, ImageDraw
import textwrap
import os

# 🔑 Gemini API
client = genai.Client(api_key="AIzaSyAMjunBE5nXnZ9q57mepTH7ksDbcYwEHCc")

# Step 1: Get trending news
def get_news():
    url = "https://news.google.com/topstories"
    res = requests.get(url)
    soup = BeautifulSoup(res.text, 'html.parser')

    headlines = [h.text for h in soup.select('h3')[:5]]
    return headlines

# Step 2: Generate script
def generate_script(topic):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Write a 30 second news script about: {topic}"
    )
    return response.text

# Step 3: Text to speech
def make_audio(text):
    tts = gTTS(text=text)
    tts.save("voice.mp3")

# Step 4: Create images
def create_images(text):
    lines = textwrap.wrap(text, width=40)
    os.makedirs("frames", exist_ok=True)

    for i, line in enumerate(lines[:6]):
        img = Image.new("RGB", (1280, 720), (0, 0, 0))
        draw = ImageDraw.Draw(img)

        draw.text((50, 300), line, fill=(255, 255, 255))
        img.save(f"frames/frame_{i}.png")

# Step 5: Create video using FFmpeg (NO moviepy)
def create_video():
    # Create video from images
    os.system(
        "ffmpeg -y -framerate 1 -i frames/frame_%d.png -c:v libx264 -r 30 -pix_fmt yuv420p video.mp4"
    )

    # Merge audio
    os.system(
        "ffmpeg -y -i video.mp4 -i voice.mp3 -c:v copy -c:a aac output.mp4"
    )

# RUN
if _name_ == "_main_":
    news = get_news()
    topic = news[0]

    print("📰 Topic:", topic)

    script = generate_script(topic)
    print("\n📜 Script:\n", script)

    make_audio(script)
    create_images(script)
    create_video()

    print("\n✅ FINAL VIDEO: output.mp4")