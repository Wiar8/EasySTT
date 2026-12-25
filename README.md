# EasySTT

Turn a recording into a subtitle file you can open in a video editor. EasySTT uses Whisper’s `base` model on the server to transcribe speech and write SubRip timestamps.

## Example

Choose `interview.mp4` in the web form and submit it. The browser downloads `interview.srt`. A subtitle might look like this:

```text
1
00:00:01,250 --> 00:00:03,500
How did you get started?
```

This is an illustration of the file format. Check the timing, names and punctuation before publishing subtitles.

## Running locally

This project is a prototype. Use a short, non-sensitive recording. The browser uploads it to the server, and the generated `.srt` remains in `uploads/`.

You’ll need Python, FFmpeg, the packages in [requirements.txt](requirements.txt) and Jinja2 for the HTML template. Whisper may download model weights on first use.

With those prerequisites available, run the following from the project root:

```sh
mkdir -p static uploads
uvicorn app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/`. Create `static/` before starting the server because the app mounts it during import.

## How it works

The [upload form](templates/index.html) sends a file to `POST /transcribe`. The [FastAPI handler](app.py) writes the media to a temporary file, transcribes it and formats each segment as an SRT cue. Files with the same base name share an output path. Keep a separate copy of any subtitles you want to retain.
