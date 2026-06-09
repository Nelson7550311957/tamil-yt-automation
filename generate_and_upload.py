"""
Tamil Motivational YouTube Automation
Generates a video with Tamil quote, gTTS voiceover, and uploads to YouTube.
Requirements: pip install moviepy gtts Pillow google-api-python-client google-auth-httplib2 google-auth-oauthlib
"""

import os
import json
import random
import datetime
from pathlib import Path

# ─── CONFIG ──────────────────────────────────────────────────────────────────
CHANNEL_NAME   = "உங்கள் சேனல் பெயர்"          # Your channel name in Tamil/English
OUTPUT_DIR     = "output"
ASSETS_DIR     = "assets"
USED_LOG       = "used_quotes.json"
VIDEO_W, VIDEO_H = 1280, 720   # 720p HD
FONT_PATH      = "/usr/share/fonts/truetype/noto/NotoSansTamil-Regular.ttf"  # Tamil font
BG_COLOR       = (15, 15, 35)   # Deep dark blue background
# ─────────────────────────────────────────────────────────────────────────────


def load_used_quotes():
    if os.path.exists(USED_LOG):
        with open(USED_LOG, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_used_quote(index):
    used = load_used_quotes()
    used.append(index)
    with open(USED_LOG, "w", encoding="utf-8") as f:
        json.dump(used, f)


def pick_quote():
    from quotes.tamil_quotes import TAMIL_QUOTES
    used = load_used_quotes()
    available = [i for i in range(len(TAMIL_QUOTES)) if i not in used]
    if not available:
        # Reset cycle when all quotes used
        open(USED_LOG, "w").write("[]")
        available = list(range(len(TAMIL_QUOTES)))
    idx = random.choice(available)
    save_used_quote(idx)
    return TAMIL_QUOTES[idx], idx


def generate_voiceover(text, output_path):
    """Generate Tamil TTS using gTTS (free)"""
    from gtts import gTTS
    tts = gTTS(text=text, lang="ta", slow=False)
    tts.save(output_path)
    print(f"✅ Voiceover saved: {output_path}")


def wrap_text(text, max_chars=18):
    """Wrap Tamil text to fit on screen"""
    words = text.split()
    lines, current = [], ""
    for word in words:
        if len(current) + len(word) + 1 <= max_chars:
            current = (current + " " + word).strip()
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def create_video_frame(quote_data, frame_number, total_frames, size=(1280, 720)):
    """Create a single PIL image frame for the video"""
    from PIL import Image, ImageDraw, ImageFont
    import math

    img = Image.new("RGB", size, color=BG_COLOR)
    draw = ImageDraw.Draw(img)
    W, H = size

    # Animated gradient background shimmer
    progress = frame_number / max(total_frames - 1, 1)
    glow_alpha = int(30 + 20 * math.sin(progress * math.pi * 2))

    # Draw decorative circles for depth
    for r, alpha in [(320, 25), (220, 20), (120, 15)]:
        overlay = Image.new("RGBA", size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        cx, cy = W // 2, H // 2
        od.ellipse([cx - r, cy - r, cx + r, cy + r],
                   fill=(80, 60, 180, alpha))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(img)

    # Gold top line
    draw.line([(80, 60), (W - 80, 60)], fill=(212, 175, 55), width=2)
    # Gold bottom line
    draw.line([(80, H - 60), (W - 80, H - 60)], fill=(212, 175, 55), width=2)

    # Load fonts — fallback to default if Tamil font not found
    try:
        font_large = ImageFont.truetype(FONT_PATH, 52)
        font_medium = ImageFont.truetype(FONT_PATH, 32)
        font_small = ImageFont.truetype(FONT_PATH, 24)
        font_tiny = ImageFont.truetype(FONT_PATH, 20)
    except Exception:
        font_large = font_medium = font_small = font_tiny = ImageFont.load_default()

    # Quote marks
    draw.text((90, 80), "\u201c", font=font_large, fill=(212, 175, 55))

    # Quote text (wrapped)
    lines = wrap_text(quote_data["quote"], max_chars=20)
    total_text_h = len(lines) * 70
    start_y = (H - total_text_h) // 2 - 30
    for i, line in enumerate(lines):
        bbox = draw.textbbox((0, 0), line, font=font_large)
        tw = bbox[2] - bbox[0]
        x = (W - tw) // 2
        # Shadow
        draw.text((x + 2, start_y + i * 70 + 2), line, font=font_large, fill=(0, 0, 0, 180))
        draw.text((x, start_y + i * 70), line, font=font_large, fill=(255, 255, 255))

    # Closing quote mark
    draw.text((W - 110, start_y + len(lines) * 70 - 10), "\u201d",
              font=font_large, fill=(212, 175, 55))

    # Divider line
    div_y = start_y + len(lines) * 70 + 30
    draw.line([(W // 2 - 80, div_y), (W // 2 + 80, div_y)],
              fill=(212, 175, 55), width=1)

    # Author
    author_text = f"— {quote_data['author']}"
    bbox = draw.textbbox((0, 0), author_text, font=font_medium)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, div_y + 15), author_text,
              font=font_medium, fill=(212, 175, 55))

    # English meaning (smaller)
    meaning = f'"{quote_data["meaning"]}"'
    bbox = draw.textbbox((0, 0), meaning, font=font_tiny)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, div_y + 60), meaning,
              font=font_tiny, fill=(180, 180, 180))

    # Channel watermark
    draw.text((W - 280, H - 45), f"🎯 {CHANNEL_NAME}",
              font=font_small, fill=(212, 175, 55))

    return img


def generate_video(quote_data, audio_path, output_path):
    """Assemble frames + audio into final MP4"""
    import numpy as np
    from moviepy.editor import (
        ImageSequenceClip, AudioFileClip, CompositeAudioClip
    )
    from moviepy.audio.AudioClip import AudioArrayClip

    print("🎬 Generating video frames...")
    fps = 24
    duration = 35  # seconds
    total_frames = fps * duration

    frames = []
    for i in range(total_frames):
        frame = create_video_frame(quote_data, i, total_frames)
        frames.append(np.array(frame))

    clip = ImageSequenceClip(frames, fps=fps)

    # Add voiceover audio
    audio = AudioFileClip(audio_path)
    # Loop or trim audio to match video length
    if audio.duration < duration:
        # Pad with silence
        silence = AudioArrayClip(
            np.zeros((int((duration - audio.duration) * 44100), 2)),
            fps=44100
        )
        from moviepy.editor import concatenate_audioclips
        audio = concatenate_audioclips([audio, silence])
    else:
        audio = audio.subclip(0, duration)

    final = clip.set_audio(audio)
    final.write_videofile(
        output_path,
        fps=fps,
        codec="libx264",
        audio_codec="aac",
        logger=None
    )
    print(f"✅ Video saved: {output_path}")


def upload_to_youtube(video_path, title, description, tags):
    """Upload video to YouTube using YouTube Data API v3"""
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    from google.oauth2.credentials import Credentials

    # Load credentials from token.json (created during first-time auth)
    creds = Credentials.from_authorized_user_file("token.json", [
        "https://www.googleapis.com/auth/youtube.upload"
    ])

    youtube = build("youtube", "v3", credentials=creds)

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": "22",      # People & Blogs
                "defaultLanguage": "ta",
                "defaultAudioLanguage": "ta",
            },
            "status": {
                "privacyStatus": "public",
                "selfDeclaredMadeForKids": False,
            }
        },
        media_body=MediaFileUpload(video_path, chunksize=-1, resumable=True)
    )

    print("📤 Uploading to YouTube...")
    response = request.execute()
    video_id = response["id"]
    print(f"✅ Uploaded! https://www.youtube.com/watch?v={video_id}")
    return video_id


def build_metadata(quote_data):
    today = datetime.date.today().strftime("%d-%m-%Y")
    title = f"இன்றைய ஊக்கமொழி | {today} | Tamil Motivation"
    description = f"""{quote_data['quote']}

— {quote_data['author']}

"{quote_data['meaning']}"

━━━━━━━━━━━━━━━━━━━━
🔔 Subscribe செய்யுங்கள் | Like | Share
தினமும் மாலை 5 மணிக்கு ஒரு ஊக்கமொழி!
━━━━━━━━━━━━━━━━━━━━

#TamilMotivation #தமிழ்ஊக்கமொழி #MotivationalQuotes #TamilQuotes #Inspiration
"""
    tags = [
        "Tamil Motivation", "தமிழ் ஊக்கமொழி", "Tamil Quotes",
        "Motivational Quotes Tamil", "Daily Motivation", "Tamil inspiration",
        "ஊக்கமொழி", "பொன்மொழி", "Tamil Status", "Short Motivation Tamil"
    ]
    return title, description, tags


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    print("🌟 Tamil YouTube Automation Starting...")
    quote_data, idx = pick_quote()
    print(f"📝 Quote #{idx}: {quote_data['quote'][:40]}...")

    today_str = datetime.date.today().strftime("%Y%m%d")
    audio_path = f"{OUTPUT_DIR}/voice_{today_str}.mp3"
    video_path = f"{OUTPUT_DIR}/video_{today_str}.mp4"

    # Step 1: Generate voiceover
    generate_voiceover(quote_data["quote"], audio_path)

    # Step 2: Create video
    generate_video(quote_data, audio_path, video_path)

    # Step 3: Build metadata
    title, description, tags = build_metadata(quote_data)

    # Step 4: Upload
    upload_to_youtube(video_path, title, description, tags)

    print("\n🎉 Done! Video uploaded successfully.")


if __name__ == "__main__":
    main()
