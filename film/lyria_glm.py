"""lyria.py TAKE ... : メイキング動画の曲（Lyria 4、声なし）"""
import sys,json,base64,urllib.request as U; from concurrent.futures import ThreadPoolExecutor
K=__import__("os").environ["GEMINI_API_KEY"]
P="""Premium cinematic electronic score for a film about an engineer building a car from nothing. Purely instrumental: no vocals, no voice, no choir, no speech. 100 BPM, D minor, 4/4. Minimal, precise, confident, modern, engineered. Deep clean analog sub bass, tight dry electronic percussion, glassy plucked synth arpeggio, wide warm analog pads, subtle mechanical textures, large cinematic low hits with long tails. Lots of space, high-end sound design, very polished wide mix. No EDM drop, no trap hi-hats, no guitar, no orchestra.
Total length exactly 2 minutes 14 seconds, with this timing. Slightly cooler and more nocturnal than usual, a wet forest at dawn: soft rain-like granular texture, water-drop plucks, deep rolling low drums:
[0:00 - 0:02] Near silence, a low sub drone fading in
[0:02 - 0:14] One huge deep impact at 0:02, then a wide misty pad and sparse slow hits
[0:14 - 0:25] Everything vanishes. Nearly empty: a faint drone and a few single glassy notes, then a slow plucked line
[0:25 - 1:01] Steady building: sub bass pulse, precise ticking percussion, glassy arpeggio, a new layer every few bars
[1:02 - 1:11] Doubt: percussion stops, dark suspended pad, a question
[1:11 - 1:32] The pulse starts again from almost nothing and rebuilds with more determination
[1:32 - 1:48] Driving arpeggio with sure-footed rolling bass, tightening
[1:48 - 1:58] The biggest section: full rhythm, wide pads, rising to a peak at 1:57
[1:58 - 2:07] Everything drops away to an intimate quiet pad and one slow pulse
[2:07 - 2:14] A final majestic low hit at 2:07, warm resolving chord, long clean fade to silence"""
def go(k):
    b=dict(model="lyria-4",input=P,response_format=dict(type="audio",mime_type="audio/wav"))
    try: r=json.load(U.urlopen(U.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","Api-Revision":"2026-05-20","x-goog-api-key":K}),timeout=290))
    except Exception as e: return k,repr(e)[:200],getattr(e,"read",lambda:b"")()[:300]
    a=[c for s in r.get("steps",[]) for c in s.get("content",[]) if c.get("type")=="audio"]
    if not a: return k,"NOAUDIO"
    open(f"music/g{k}.wav","wb").write(base64.b64decode(a[-1]["data"])); return k,"OK"
for r in ThreadPoolExecutor(3).map(go,sys.argv[1:]): print(*r,flush=True)
