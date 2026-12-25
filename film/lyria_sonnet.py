"""lyria.py TAKE ... : メイキング動画の曲（Lyria 4、声なし）"""
import sys,json,base64,urllib.request as U; from concurrent.futures import ThreadPoolExecutor
K=__import__("os").environ["GEMINI_API_KEY"]
P="""Premium cinematic electronic score for a film about an engineer building a car from nothing. Purely instrumental: no vocals, no voice, no choir, no speech. 100 BPM, D minor, 4/4. Minimal, precise, confident, modern, engineered. Deep clean analog sub bass, tight dry electronic percussion, glassy plucked synth arpeggio, wide warm analog pads, subtle mechanical textures, large cinematic low hits with long tails. Lots of space, high-end sound design, very polished wide mix. No EDM drop, no trap hi-hats, no guitar, no orchestra.
Total length exactly 2 minutes 11 seconds, with this timing. Slightly warmer and drier than usual, wide open desert space, a deep wooden pulse:
[0:00 - 0:02] Near silence, a low sub drone fading in
[0:02 - 0:14] One huge deep impact at 0:02, then a warm majestic pad and sparse slow hits
[0:14 - 0:25] Everything vanishes. Nearly empty: a faint drone and a few single glassy notes, then a slow plucked line
[0:25 - 0:58] Steady building: sub bass pulse, precise ticking percussion, glassy arpeggio, a new layer every few bars
[0:58 - 1:07] Doubt: percussion stops, dark suspended pad, a question
[1:07 - 1:29] The pulse starts again from almost nothing and rebuilds with more determination
[1:29 - 1:45] Driving arpeggio with patient warm bass, tightening
[1:45 - 1:55] The biggest section: full rhythm, wide pads, rising to a peak at 1:54
[1:55 - 2:04] Everything drops away to an intimate quiet pad and one slow pulse
[2:04 - 2:11] A final majestic low hit at 2:04, warm resolving chord, long clean fade to silence"""
def go(k):
    b=dict(model="lyria-4",input=P,response_format=dict(type="audio",mime_type="audio/wav"))
    try: r=json.load(U.urlopen(U.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","Api-Revision":"2026-05-20","x-goog-api-key":K}),timeout=290))
    except Exception as e: return k,repr(e)[:200],getattr(e,"read",lambda:b"")()[:300]
    a=[c for s in r.get("steps",[]) for c in s.get("content",[]) if c.get("type")=="audio"]
    if not a: return k,"NOAUDIO"
    open(f"music/h{k}.wav","wb").write(base64.b64decode(a[-1]["data"])); return k,"OK"
for r in ThreadPoolExecutor(3).map(go,sys.argv[1:]): print(*r,flush=True)
