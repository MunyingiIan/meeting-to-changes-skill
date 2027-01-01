"""Pass 2: English (and mixed Swahili) with the original Whisper. Offline. Saves work/pass2.jsonl, never prints words. Safe to restart."""
import glob, json, os, time, zlib
import audio as t
import torch, transformers
from transformers import AutoModelForSpeechSeq2Seq, AutoProcessor
transformers.logging.set_verbosity_error()
os.umask(0o077)
rows = [json.loads(l) for l in open("work/pass1.jsonl")]
audio = t.load_audio(glob.glob("*.m4a")[0])
P = t.MODELS / "whisper"
pr = AutoProcessor.from_pretrained(P)
m = AutoModelForSpeechSeq2Seq.from_pretrained(P, dtype=torch.float32).to(t.DEVICE).eval()
L = m.generation_config.lang_to_id
EN, SW = L["<|en|>"], L["<|sw|>"]
def looped(text, secs):
    raw = text.encode()
    return len(text.split()) > 5 * secs or (len(raw) > 60 and len(raw) / len(zlib.compress(raw)) > 2.4)
def say(x, lang, **kw):
    g = m.generate(x, language=lang, task="transcribe", max_new_tokens=160, num_beams=1, return_dict_in_generate=True, output_scores=True, **kw)
    sc = m.compute_transition_scores(g.sequences, g.scores, normalize_logits=True)
    out = []
    for s, txt in zip(sc, pr.batch_decode(g.sequences, skip_special_tokens=True)):
        s = s[torch.isfinite(s) & (s != 0)]
        out.append((txt.strip(), float(s.mean()) if len(s) else -9.0))
    return out
path = "work/pass2.jsonl"
done = {json.loads(l)["i"] for l in open(path)} if os.path.exists(path) else set()
todo = [r for r in rows if r["i"] not in done]; t0 = time.time(); n = 0
with open(path, "a", encoding="utf-8") as out, torch.inference_mode():
    for k in range(0, len(todo), 32):
        group = todo[k:k + 32]; feats = []; langs = []
        for r in group:
            x = pr(audio[r["a"]:r["b"]], sampling_rate=t.RATE, return_tensors="pt").input_features.to(t.DEVICE)
            l = m(x, decoder_input_ids=torch.tensor([[50258]], device=t.DEVICE)).logits[0, -1].float()
            p = float(torch.stack([l[EN], l[SW]]).softmax(0)[0]); feats.append(x); langs.append(p)
        for lang, pick in (("en", [j for j, p in enumerate(langs) if p >= .5]), ("sw", [j for j, p in enumerate(langs) if p < .5])):
            for q in range(0, len(pick), 6):
                js = pick[q:q + 6]
                for j, (txt, lp) in zip(js, say(torch.cat([feats[j] for j in js]), lang)):
                    r = group[j]; secs = (r["b"] - r["a"]) / t.RATE; bad = looped(txt, secs)
                    if bad:
                        txt, lp = say(feats[j], lang, no_repeat_ngram_size=3)[0]; bad = looped(txt, secs)
                    out.write(json.dumps({"i": r["i"], "p_en": round(langs[j], 3), "lang": lang, "logp": round(lp, 3), "loop": bad, "text": txt}, ensure_ascii=False) + "\n")
        out.flush(); n += len(group); print(f"{n}/{len(todo)} {time.time()-t0:.0f}s", flush=True)
print("PASS2 DONE", flush=True)
