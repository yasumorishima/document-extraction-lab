"""Set C of the ML-suggestion check, answered through the Claude API (added 2026-12-22).
Pre-registration: results/preregistration-ml-check-2026-12.md, addendum 5.
One call per item, no answer key needed or read: the model sees the enlarged glyph (red bars above and below) over the
line it stands in, as on the check page, and the suggestion if there is one.
Usage: python check_ml_api.py <items.json> <folder with img/> <out dir> [runs] [workers] [max USD]
Key: ANTHROPIC_API_KEY. Replies on disk are skipped, so it can be re-run. Writes <out>/answers-<model>-run<N>.json.
"""
import base64, io, json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import anthropic
from PIL import Image, ImageDraw

PRICE = {"claude-opus-5-5": (4, 20), "claude-sonnet-5-5": (2, 10), "claude-haiku-5-5": (0.10, 0.50)}   # USD per 1M tokens
HEAD = ("画像は公的資料の一部です。上段は拡大、下段は同じ字を含む前後の行です。"
        "どちらも、赤い線で上下をはさまれた図形が対象です。赤い線は印で、字の一部ではありません。\n")
SUGGEST = HEAD + ("この字の候補は「{s}」です。候補には間違いも混ざっています。画像の字を見て、候補が正しいか答えてください。"
                  "全角と半角の違いは同じとみなします。\n"
                  "JSON だけを返してください：{{\"verdict\": \"ok\" または \"wrong\", \"fix\": 違うときの正しい字 1 字。"
                  "字でない図形なら \"NON\"、分からないときや ok のときは null}}")
TYPE = HEAD + ("この字は何ですか。JSON だけを返してください：{\"typed\": 字 1 字。字でない図形なら \"NON\"、"
               "読めなければ \"UNKNOWN\"}")

def view(im, box, span, W, H, gap):
    x, y, w, h = box; s = min(W / (span * 400 / 72 + w), (H - 22) / h)
    cx, cy = x + w / 2, y + h / 2
    out = Image.new("RGB", (W, H), "white")
    out.paste(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS), (round(W / 2 - cx * s), round(H / 2 - cy * s)))
    d = ImageDraw.Draw(out); hw = max(w * s, 8) / 2; t, b = H / 2 - h * s / 2, H / 2 + h * s / 2
    for y0 in (t - gap - 4, b + gap): d.rectangle([W / 2 - hw, y0, W / 2 + hw, y0 + 4], fill="#e0302b")
    return out

def picture(root, it):
    im = Image.open(root / it["img"]).convert("RGB")
    out = Image.new("RGB", (800, 350), "#888888")
    out.paste(view(im, it["box"], 44, 800, 220, 7), (0, 0)); out.paste(view(im, it["box"], 150, 800, 124, 4), (0, 226))
    f = io.BytesIO(); out.save(f, "PNG"); return base64.standard_b64encode(f.getvalue()).decode()

def parse(text, kind):
    d = json.loads(text[text.index("{"):text.rindex("}") + 1])
    if kind == "suggest":
        assert d["verdict"] in ("ok", "wrong"); return {"verdict": d["verdict"], "fix": d.get("fix")}
    assert isinstance(d["typed"], str) and d["typed"]; return {"typed": d["typed"]}

if __name__ == "__main__":
    items = json.load(open(sys.argv[1])); root, out = Path(sys.argv[2]), Path(sys.argv[3])
    runs, workers, cap = (int(sys.argv[4]) if len(sys.argv) > 4 else 3), (int(sys.argv[5]) if len(sys.argv) > 5 else 8), float(sys.argv[6] if len(sys.argv) > 6 else 5)
    client = anthropic.Anthropic(max_retries=6); raw = out / "raw"; raw.mkdir(parents=True, exist_ok=True)
    pics = {it["id"]: picture(root, it) for it in items}
    spent, lock = [0.0], threading.Lock()
    def one(job):
        model, run, it = job; dest = raw / f"{model}-run{run}-{it['id']}.json"
        if dest.exists(): return json.load(open(dest))
        if spent[0] > cap: return None
        t0 = time.time()
        r = client.messages.create(model=model, max_tokens=4000, thinking={"type": "adaptive"}, output_config={"effort": "high"},
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": pics[it["id"]]}},
                {"type": "text", "text": SUGGEST.format(s=it["suggestion"]) if it["kind"] == "suggest" else TYPE}]}])
        text = "".join(b.text for b in r.content if b.type == "text"); u = r.usage; pi, po = PRICE[model]
        rec = {"id": it["id"], "kind": it["kind"], "model_served": r.model, "stop_reason": r.stop_reason, "input_tokens": u.input_tokens,
               "output_tokens": u.output_tokens, "usd_estimate": round((u.input_tokens * pi + u.output_tokens * po) / 1e6, 6),
               "seconds": round(time.time() - t0, 1), "text": text}
        try: rec.update(parse(text, it["kind"]))
        except Exception as e: rec["broken"] = f"{type(e).__name__}: {e}"
        with lock: spent[0] += rec["usd_estimate"]
        json.dump(rec, open(dest, "w"), ensure_ascii=False); return rec
    jobs = [(m, n, it) for m in PRICE for n in range(1, runs + 1) for it in items]
    with ThreadPoolExecutor(workers) as ex: res = list(ex.map(one, jobs))
    for m in PRICE:
        for n in range(1, runs + 1):
            rs = [r for (a, b, _), r in zip(jobs, res) if (a, b) == (m, n)]
            assert all(rs), "stopped at the cost cap"
            json.dump(rs, open(out / f"answers-{m.replace('claude-', '')}-run{n}.json", "w"), ensure_ascii=False, indent=1)
            print(m, n, "broken", sum("broken" in r for r in rs), "usd", round(sum(r["usd_estimate"] for r in rs), 4), "out tokens", sum(r["output_tokens"] for r in rs))
    print("spent this call", round(spent[0], 4))
