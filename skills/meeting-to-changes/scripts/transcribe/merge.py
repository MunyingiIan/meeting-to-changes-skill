"""Join both passes into one text file. Prints counts only."""
import glob, json, os
import audio as t
os.umask(0o077)
one = [json.loads(l) for l in open("work/pass1.jsonl")]
two = {json.loads(l)["i"]: json.loads(l) for l in open("work/pass2.jsonl")}
target = glob.glob("*.m4a")[0][:-4] + ".transcript.txt"
n = dict(both=0, ks_only=0, en_only=0, none=0, unclear=0)
with open(target, "w", encoding="utf-8") as f:
    f.write("MACHINE TRANSCRIPT, NOT CHECKED BY A PERSON\n\n"
            "Each block starts with its time in the recording. Speakers are not separated.\n"
            "KS = heard as Kikuyu or Swahili (this model does not know English, so English comes out misspelled here).\n"
            "EN = heard as English or Swahili (this model does not know Kikuyu, so Kikuyu comes out wrong here).\n"
            "Read the line that makes sense for that moment. (?) = the model was unsure, listen again.\n\n")
    for r in one:
        w = two[r["i"]]; ks, en = r["text"], w["text"]
        ok1 = len(ks.split()) >= 2 and r["conf"] >= .45
        ok2 = bool(en) and not w["loop"] and w["logp"] > -1.3 and not (len(ks.split()) <= 1 and len(en.split()) <= 4)
        f.write(f"[{t.stamp(r['a'])}]\n")
        lines = []
        if ok1: q = r["conf"] < .7; n["unclear"] += q; lines.append((1 - w["p_en"], f"KS{' (?)' if q else ''}: {ks}"))
        if ok2: lines.append((w["p_en"], f"EN{' (?)' if w['logp'] < -.8 else ''}: {en}"))
        n["both" if ok1 and ok2 else "ks_only" if ok1 else "en_only" if ok2 else "none"] += 1
        f.write("\n".join(s for _, s in sorted(lines, reverse=True)) or "(no clear speech)")
        f.write("\n\n")
os.chmod(target, 0o600)
print("MERGED", target, n, "loops dropped", sum(w["loop"] for w in two.values()))
