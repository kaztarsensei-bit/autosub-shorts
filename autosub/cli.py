import argparse
import os

import numpy as np
from faster_whisper import WhisperModel
from moviepy import CompositeVideoClip, ImageClip, VideoFileClip
from PIL import Image, ImageDraw, ImageFont


def load_font(path, size):
    candidates = (path, "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf")
    for candidate in filter(None, candidates):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    print("Police TTF introuvable ; police intégrée utilisée.")
    return ImageFont.load_default()


def create_word_image(text, font, color, stroke=5):
    text = text.upper().strip()
    if not text:
        return None
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    box = probe.textbbox((0, 0), text, font=font, stroke_width=stroke)
    pad = stroke + 6
    image = Image.new("RGBA", (box[2] - box[0] + pad * 2, box[3] - box[1] + pad * 2))
    draw = ImageDraw.Draw(image)
    x, y = pad - box[0], pad - box[1]
    draw.text((x + 3, y + 4), text, font=font, fill=(0, 0, 0, 180), stroke_width=stroke)
    draw.text((x, y), text, font=font, fill=color, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return np.asarray(image)


def parse_color(value):
    value = value.removeprefix("#")
    if len(value) != 6:
        raise ValueError("La couleur doit être au format #RRGGBB, par exemple #FFE600.")
    try:
        return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError as exc:
        raise ValueError("La couleur doit être au format #RRGGBB, par exemple #FFE600.") from exc


def generate_subtitled_video(input_path, output_path, model_size="base", language=None, font_path=None, color="#FFE600"):
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Vidéo introuvable : {input_path}")
    if os.path.normcase(os.path.abspath(input_path)) == os.path.normcase(os.path.abspath(output_path)):
        raise ValueError("Le fichier de sortie doit être différent de la vidéo source.")

    rgb = parse_color(color)
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    video = VideoFileClip(input_path)
    final_video = None
    try:
        if video.audio is None:
            raise ValueError("La vidéo ne contient pas de piste audio.")

        print(f"Chargement du modèle Whisper ({model_size})...")
        model = WhisperModel(model_size, device="auto", compute_type="int8")
        print("Transcription mot à mot en cours...")
        segments, _ = model.transcribe(input_path, language=language, word_timestamps=True)

        width, height = video.size
        font = load_font(font_path, max(24, int(width * 0.085)))
        clips = [video]
        count = 0
        for segment in segments:
            for word in segment.words or ():
                duration = word.end - word.start
                if duration <= 0.05 or not word.word.strip():
                    continue
                image = create_word_image(word.word, font, rgb)
                y = max(0, int(height * 0.68 - image.shape[0] / 2))
                clips.append(ImageClip(image).with_start(word.start).with_duration(duration).with_position(("center", y)))
                count += 1

        if not count:
            print("Aucune parole détectée ; la vidéo sera rendue sans sous-titres.")
        print(f"Rendu de la vidéo avec {count} sous-titres...")
        final_video = CompositeVideoClip(clips, size=video.size)
        final_video.write_videofile(output_path, codec="libx264", audio_codec="aac", fps=video.fps or 30, logger="bar")
        print(f"Terminé : {output_path}")
    finally:
        if final_video:
            final_video.close()
        video.close()


def main():
    parser = argparse.ArgumentParser(description="Sous-titres dynamiques mot à mot pour vidéos courtes.")
    parser.add_argument("input", help="Vidéo source, par exemple video.mp4")
    parser.add_argument("-o", "--output", default="output_subtitled.mp4", help="Fichier vidéo créé")
    parser.add_argument("-m", "--model", default="base", choices=("tiny", "base", "small", "medium"), help="Taille du modèle Whisper")
    parser.add_argument("-l", "--lang", default=None, help="Langue, par exemple fr (détection automatique par défaut)")
    parser.add_argument("-f", "--font", default=None, help="Chemin vers une police TTF")
    parser.add_argument("-c", "--color", default="#FFE600", help="Couleur du texte au format #RRGGBB")
    args = parser.parse_args()
    try:
        generate_subtitled_video(args.input, args.output, args.model, args.lang, args.font, args.color)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.exit(1, f"Erreur : {exc}\n")


if __name__ == "__main__":
    main()
