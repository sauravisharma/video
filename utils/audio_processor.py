
import os
import glob
import uuid
import shutil
import subprocess
import yt_dlp

DOWNLOAD_DIR = "downloads"
CHUNK_DIR = os.path.join(DOWNLOAD_DIR, "chunks")

os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(CHUNK_DIR, exist_ok=True)


# ==========================================
# 1. LOCATE FFMPEG
# ==========================================

def get_ffmpeg_path():
    """Locate FFmpeg executable."""

    ffmpeg = shutil.which("ffmpeg")

    if not ffmpeg:
        raise RuntimeError(
            "FFmpeg not found. Install FFmpeg and add it to PATH."
        )

    return ffmpeg


# ==========================================
# 2. RUN FFMPEG
# ==========================================

def run_ffmpeg(command):
    """Execute FFmpeg and report errors."""

    result = subprocess.run(
        command,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True
    )

    if result.returncode != 0:
        raise RuntimeError(
            f"FFmpeg processing failed:\n{result.stderr[-3000:]}"
        )


# ==========================================
# 3. DOWNLOAD YOUTUBE AUDIO
# ==========================================

def download_youtube_audio(url: str) -> str:
    """
    Download YouTube audio and convert to mono 16kHz WAV.
    Uses a unique folder for every download to avoid file conflicts.
    """

    ffmpeg = get_ffmpeg_path()

    # Create unique directory for this processing session.
    session_id = uuid.uuid4().hex[:10]

    session_dir = os.path.join(
        DOWNLOAD_DIR,
        session_id
    )

    os.makedirs(session_dir, exist_ok=True)

    output_path = os.path.join(
        session_dir,
        "%(id)s.%(ext)s"
    )

    ydl_opts = {
        "format": "bestaudio/best",

        "outtmpl": output_path,

        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
            }
        ],

        "postprocessor_args": [
            "-ac", "1",
            "-ar", "16000",
            "-c:a", "pcm_s16le"
        ],

        "ffmpeg_location": ffmpeg,

        "quiet": True,
        "no_warnings": True,
        "noplaylist": True,

        # Avoid reusing incomplete downloads.
        "continuedl": False,
        "overwrites": True,

        # Retry temporary network failures.
        "retries": 5,
        "fragment_retries": 5,

        "windowsfilenames": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:

            info = ydl.extract_info(
                url,
                download=True
            )

            filename = ydl.prepare_filename(info)

            filename = (
                os.path.splitext(filename)[0] + ".wav"
            )

            if not os.path.exists(filename):
                raise FileNotFoundError(
                    f"Downloaded WAV not found: {filename}"
                )

            return filename

    except Exception:
        # Clean up incomplete download files.
        shutil.rmtree(
            session_dir,
            ignore_errors=True
        )
        raise


# ==========================================
# 4. CONVERT LOCAL FILE TO WAV
# ==========================================

def convert_to_wav(input_path: str) -> str:
    """Convert local audio/video to mono 16kHz WAV."""

    if not os.path.exists(input_path):
        raise FileNotFoundError(
            f"Input file not found: {input_path}"
        )

    ffmpeg = get_ffmpeg_path()

    output_path = (
        os.path.splitext(input_path)[0]
        + "_converted.wav"
    )

    command = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel", "error",

        "-i", input_path,
        "-vn",

        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",

        output_path
    ]

    run_ffmpeg(command)

    if not os.path.exists(output_path):
        raise RuntimeError(
            "WAV conversion failed."
        )

    return output_path


# ==========================================
# 5. SPLIT AUDIO INTO CHUNKS
# ==========================================

def chunk_audio(
    wav_path: str,
    chunk_minutes: int = 5,
    session_id: str = None
) -> list:
    """
    Split audio into five-minute WAV chunks.
    Uses FFmpeg instead of loading the entire audio into RAM.
    """

    if not os.path.exists(wav_path):
        raise FileNotFoundError(
            f"WAV file not found: {wav_path}"
        )

    if chunk_minutes <= 0:
        raise ValueError(
            "chunk_minutes must be greater than zero."
        )

    ffmpeg = get_ffmpeg_path()

    # Unique chunk directory prevents concurrent
    # analyses from deleting each other's chunks.
    if session_id is None:
        session_id = uuid.uuid4().hex[:10]

    output_dir = os.path.join(
        CHUNK_DIR,
        session_id
    )

    os.makedirs(output_dir, exist_ok=True)

    output_pattern = os.path.join(
        output_dir,
        "chunk_%03d.wav"
    )

    command = [
        ffmpeg,
        "-y",
        "-hide_banner",
        "-loglevel", "error",

        "-i", wav_path,
        "-map", "0:a:0",

        "-f", "segment",
        "-segment_time", str(chunk_minutes * 60),
        "-reset_timestamps", "1",

        "-c:a", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",

        output_pattern
    ]

    run_ffmpeg(command)

    chunks = sorted(
        glob.glob(
            os.path.join(
                output_dir,
                "chunk_*.wav"
            )
        )
    )

    if not chunks:
        shutil.rmtree(
            output_dir,
            ignore_errors=True
        )

        raise RuntimeError(
            "No audio chunks were generated."
        )

    print(
        f"Successfully created {len(chunks)} audio chunks."
    )

    return chunks


# ==========================================
# 6. PROCESS INPUT
# ==========================================

def process_input(source: str) -> list:
    """
    Download or convert input and split into chunks.
    Returns a list of WAV chunk paths.
    """

    session_id = uuid.uuid4().hex[:10]

    wav_path = None

    try:

        if source.startswith(
            ("http://", "https://")
        ):

            print(
                "Detected YouTube URL. Downloading audio..."
            )

            wav_path = download_youtube_audio(
                source
            )

        else:

            print(
                "Detected local file. Converting to WAV..."
            )

            wav_path = convert_to_wav(
                source
            )

        print(
            "Splitting audio into five-minute chunks..."
        )

        chunks = chunk_audio(
            wav_path,
            chunk_minutes=5,
            session_id=session_id
        )

        print(
            f"Audio ready: {len(chunks)} chunks created."
        )

        return chunks

    finally:

        # Delete intermediate WAV after chunking.
        # Do not delete the original uploaded file.
        if wav_path and os.path.exists(wav_path):

            try:
                os.remove(wav_path)

            except PermissionError:
                print(
                    "Warning: Intermediate WAV is still in use."
                )
