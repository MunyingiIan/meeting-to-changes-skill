"""Pass 1: Kikuyu and Swahili with AfriVoices. Offline. Saves work/pass1.jsonl, never prints words. Safe to restart."""
import glob, json, os, time
import audio as t
import torch
from transformers import Wav2Vec2BertForCTC, Wav2Vec2BertProcessor
os.umask(0o077); os.makedirs("work", exist_ok=True)
audio = t.load_audio(glob.glob("*.m4a")[0]); pieces = t.split(audio)
P = t.MODELS / "afrivoices"
proc = Wav2Vec2BertProcessor.from_pretrained(P)
model = Wav2Vec2BertForCTC.from_pretrained(P, dtype=torch.float32).to(t.DEVICE).eval()
blank = proc.tokenizer.pad_token_id
done = sum(1 for _ in open("work/pass1.jsonl")) if os.path.exists("work/pass1.jsonl") else 0
t0 = time.time()
with open("work/pass1.jsonl", "a", encoding="utf-8") as out:
    for i, (a, b) in enumerate(pieces):
        if i < done: continue
        with torch.inference_mode():
            x = proc(audio[a:b], sampling_rate=t.RATE, return_tensors="pt").to(t.DEVICE)
            p, ids = model(**x).logits[0].float().softmax(-1).max(-1)
        keep = ids != blank
        conf = float(p[keep].mean()) if keep.any() else 0.0
        out.write(json.dumps({"i": i, "a": a, "b": b, "conf": round(conf, 4), "text": proc.batch_decode(ids[None])[0].strip()}, ensure_ascii=False) + "\n"); out.flush()
        if (i + 1) % 50 == 0: print(f"{i+1}/{len(pieces)} {time.time()-t0:.0f}s", flush=True)
print("PASS1 DONE", flush=True)
