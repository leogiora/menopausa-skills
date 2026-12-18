"""Local fallback when ElevenLabs Scribe is unavailable: faster-whisper (medium, word timestamps) -> Scribe-shaped JSON.

  python whisper_words.py <video> <edit_dir>      # writes <edit_dir>/transcripts/<video stem>.json
Review names and brands afterwards (it hears "short" for "shot", "pinhão sincero" for "opinião sincera").
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

src, edit = Path(sys.argv[1]), Path(sys.argv[2])
MODEL = sys.argv[3] if len(sys.argv) > 3 else "large-v3"  # large-v3 hears names/brands much better than medium (IMG_4837)
HINT = ("Menopausa Cancelada, Shot da Libido, MenoFarma, Femme Healthy, ômega 3, colágeno, libido, lubrificação, "
        "menopausa, Black Friday, Black November, AndroClinic, Pinus pinaster, direct, minha linda.")
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
segs, _ = WhisperModel(MODEL, device="cpu", compute_type="int8").transcribe(audio, language="pt", word_timestamps=True, beam_size=5,
                                                                         initial_prompt=HINT, condition_on_previous_text=False)
words = [{"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "type": "word"} for s in segs for w in s.words]
out = edit / "transcripts" / f"{src.stem}.json"
out.parent.mkdir(parents=True, exist_ok=True)
json.dump({"words": words}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
print(len(words), "words ->", out)
