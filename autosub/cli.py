import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from faster_whisper import WhisperModel
from moviepy import VideoFileClip, ImageClip, CompositeVideoClip


def create_word_image(
    text,
    width,
    height,
    font_path=None,
    font_size=85,
    text_color=(255, 230, 0),
    stroke_color=(0, 0, 0),
    stroke_width=8,
):
    """Genere une image transparente avec le mot stylise."""
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    try:
        font = ImageFont.truetype(font_path or "arialbd.ttf", font_size)
    except IOError:
        font = ImageFont.load_default()

    text = text.upper().strip()
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]

    x = (width - text_w) // 2
    y = int(height * 0.68) - (text_h // 2)

    draw.text((x + 4, y + 6), text, font=font, fill=(0, 0, 0, 180))
    draw.text(
        (x, y),
        text,
        font=font,
        fill=text_color,
        stroke_width=stroke_width,
        stroke_fill=stroke_color,
    )
    return np.array(img)


def generate_subtitled_video(
    input_path,
    output_path,
    model_size="base",
    language=None,
    font_path=None,
    color="#FFE600",
):
    print(f"Chargement du modele Whisper ({model_size})...")
    model = WhisperModel(model_size, device="auto", compute_type="int8")

    print("Transcription mot a mot en cours...")
    segments, _ = model.transcribe(input_path, language=language, word_timestamps=True)

    video = VideoFileClip(input_path)
    w, h = video.size
    clips = [video]

    hex_color = color.lstrip("#")
    rgb_color = tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))

    word_count = 0
    for segment in segments:
        if not segment.words:
            continue
        for word in segment.words:
            duration = word.end - word.start
            if duration <= 0.05:
                continue

            img_array = create_word_image(
                word.word,
                w,
                h,
                font_path=font_path,
                font_size=int(w * 0.085),
                text_color=rgb_color,
            )

            txt_clip = (
                ImageClip(img_array)
                .with_start(word.start)
                .with_duration(duration)
            )
            clips.append(txt_clip)
            word_count += 1

    print(f"Rendu de la video avec {word_count} sous-titres dynamiques...")
    final_video = CompositeVideoClip(clips)
    final_video.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        fps=video.fps or 30,
        logger="bar",
    )
    print(f"Termine ! Video enregistree sous : {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="Generateur local de sous-titres dynamiques style TikTok/Shorts."
    )
    parser.add_argument("input", help="Chemin vers la video source (ex: video.mp4)")
    parser.add_argument(
        "-o", "--output", default="output_subtitled.mp4", help="Chemin de la video de sortie"
    )
    parser.add_argument(
        "-m",
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium"],
        help="Taille du modele Whisper",
    )
    parser.add_argument(
        "-l", "--lang", default=None, help="Code langue (ex: fr, en). Auto-detecte par defaut."
    )
    parser.add_argument(
        "-f", "--font", default=None, help="Chemin vers une police .ttf personnalisee"
    )
    parser.add_argument(
        "-c", "--color", default="#FFE600", help="Couleur du texte en hexadecimal (defaut: #FFE600)"
    )

    args = parser.parse_args()
    generate_subtitled_video(
        args.input, args.output, args.model, args.lang, args.font, args.color
    )


if __name__ == "__main__":
    main()
