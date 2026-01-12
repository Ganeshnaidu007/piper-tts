import subprocess
import re
import shutil
from pathlib import Path

# ================= PATH CONFIG =================

BASE_DIR = Path(__file__).parent
MODELS_DIR = BASE_DIR / "piper_models"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# ================= TELUGU NEWS TEXT =================

TELUGU_TEXT = """
2017-2019 మరో ఆసక్తికర క్రికెట్ సమరానికి సమయం ఆసన్నమైంది. చాలా రోజుల తరువాత తిరిగి
రోహిత్ - విరాట్ బ్యాటింగ్ విన్యాసాలు చూసేందుకు అభిమానులకు అవకాశం దక్కింది.
న్యూజీలాండ్ - భారత్ మధ్య సిరీస్ ఈ నెల 11వ తేదీ నుంచి ప్రారంభం కానుంది.
వన్డేల్లో రోహిత్ - కోహ్లీ ఆడనుండటంతో అభిమానుల్లో అంచనాలు పెరిగిపోతున్నాయి.
ఇదే సమయంలో కివీస్ కెప్టెన్ బ్రేస్ వెల్ ఈ ఇద్దరూ టీంలో కొనసాగటం.. వారి ఆట పైన
ఆసక్తి కర విశ్లేషణ చేసారు. తొలి వన్డే ముందు కివీస్ కెప్టెన్ కామెంట్స్
కీలకంగా మారుతున్నాయి.
"""

# ================= VOICES =================

VOICES = {
    "1": ("padmavathi", MODELS_DIR / "padmavathi.onnx"),
    "2": ("maya", MODELS_DIR / "maya.onnx"),
}

# ================= TEXT NORMALIZATION =================

def normalize_text(text):
    text = re.sub(r"\.{2,}", " ", text)
    text = text.replace(".", " ")
    text = text.replace("।", " ")
    text = re.sub(r"\s*-\s*", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

FINAL_TEXT = normalize_text(TELUGU_TEXT)

# ================= AUDIO PROCESSING FILTER =================

AUDIO_FILTER = (
    "silenceremove=start_periods=1:start_silence=0:start_threshold=-50dB:"
    "stop_periods=-1:stop_silence=0.03:stop_threshold=-45dB,"
    "atempo=1.05,"
    "highpass=90,"
    "lowpass=10000,"
    "equalizer=f=200:t=q:w=1:g=1.2,"
    "equalizer=f=2800:t=q:w=1:g=2.2,"
    "equalizer=f=6000:t=q:w=1:g=-1.8,"
    "acompressor=threshold=-24dB:ratio=4:attack=5:release=120,"
    "acompressor=threshold=-14dB:ratio=6:attack=2:release=80,"
    "volume=1.2,"
    "alimiter=limit=-1dB,"
    "loudnorm=I=-16:TP=-1:LRA=9"
)

# ================= PIPELINE =================

def generate_final_audio(voice_key):
    voice_name, model_path = VOICES[voice_key]

    temp_raw = OUTPUT_DIR / f"_{voice_name}_tmp.wav"
    final_out = OUTPUT_DIR / f"telugu_{voice_name}_TV9_FINAL.wav"

    # Piper (single pass)
    subprocess.run([
        "piper",
        "--model", str(model_path),
        "--output_file", str(temp_raw),
        "--text", FINAL_TEXT
    ], check=True)

    # FFmpeg processing
    subprocess.run([
        "ffmpeg", "-y",
        "-i", str(temp_raw),
        "-af", AUDIO_FILTER,
        str(final_out)
    ], check=True)

    # Cleanup raw audio
    temp_raw.unlink(missing_ok=True)

    return final_out

# ================= MAIN =================

if __name__ == "__main__":
    print("\nGenerating news anchor voices...\n")

    outputs = {}
    for key in VOICES:
        outputs[key] = generate_final_audio(key)

    print("\nSelect voice for next step:")
    print("1 → Padmavathi (Strong TV news)")
    print("2 → Maya (Softer female)")

    choice = input("\nEnter 1 or 2: ").strip()
    while choice not in outputs:
        choice = input("Invalid choice. Enter 1 or 2: ").strip()

    selected_file = outputs[choice]
    final_selected = OUTPUT_DIR / "final_selected_audio.wav"
    shutil.copy(selected_file, final_selected)

    print(f"\n✓ Selected audio ready: {final_selected}")
