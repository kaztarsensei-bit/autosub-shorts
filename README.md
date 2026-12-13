# autosub-shorts

Generate animated, word-by-word subtitles for vertical videos. Speech is transcribed on your computer with faster-whisper; Pillow draws each word, and MoviePy with FFmpeg renders the final video.

## Features

- Local speech transcription with word timestamps
- Bold uppercase subtitles with outline and shadow
- French and other transcription languages supported by Whisper
- Custom font, text color, output path, and Whisper model
- MoviePy 2 compatible rendering

## Requirements

- Python 3.9 or newer
- FFmpeg available on your PATH
- A video file with an audio track

The first run downloads the selected Whisper model. After that, transcription runs locally.

## Install from source

```powershell
git clone https://github.com/kaztarsensei-bit/autosub-shorts.git
cd autosub-shorts
python -m pip install -e .
```

Check the command:

```powershell
autosub --help
```

## Use

Transcribe French speech and create a subtitled video:

```powershell
autosub video.mp4 -o sortie.mp4 -l fr
```

Choose a model, font, and text color:

```powershell
autosub video.mp4 -o sortie.mp4 -l fr -m small -f "C:\Windows\Fonts\arialbd.ttf" -c "#FFE600"
```

If no font is supplied, the program tries common system fonts and then uses Pillow's built-in font. The output folder is created when needed. A video with no detected speech is still rendered without subtitles.

## Options

| Option | Meaning | Default |
| --- | --- | --- |
| `input` | Source video path | Required |
| `-o`, `--output` | Output video path | `output_subtitled.mp4` |
| `-m`, `--model` | Whisper model: `tiny`, `base`, `small`, or `medium` | `base` |
| `-l`, `--lang` | Language code, such as `fr` or `en` | Detect automatically |
| `-f`, `--font` | Path to a `.ttf` font | System fallback |
| `-c`, `--color` | Subtitle color in `#RRGGBB` format | `#FFE600` |

## License

MIT. See [LICENSE](LICENSE).
