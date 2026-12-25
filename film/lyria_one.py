"""lyria.py TAKE ... : メイキング動画の曲（Lyria 4、声なし）"""
import sys,json,base64,urllib.request as U; from concurrent.futures import ThreadPoolExecutor
K=__import__("os").environ["GEMINI_API_KEY"]
P="""Premium cinematic electronic score for a film about an engineer building a car from nothing. Purely instrumental: no vocals, no voice, no choir, no speech. 100 BPM, D minor, 4/4. Minimal, precise, confident, modern, engineered. Deep clean analog sub bass, tight dry electronic percussion, glassy plucked synth arpeggio, wide warm analog pads, subtle mechanical textures, large cinematic low hits with long tails. Lots of space, high-end sound design, very polished wide mix. No EDM drop, no trap hi-hats, no guitar, no orchestra.
Total length exactly 2 minutes 2 seconds, with this timing:
[0:00 - 0:02] Near silence, a low sub drone fading in
[0:02 - 0:14] One huge deep impact at 0:02, then a warm majestic pad and sparse slow hits
[0:14 - 0:24] Everything vanishes. Nearly empty: a faint drone and a few single glassy notes, waiting, then a slow plucked line
[0:24 - 0:45] Steady building: sub bass pulse, precise ticking percussion, glassy arpeggio, a new layer every few bars
[0:45 - 1:02] The same groove, fuller and more confident
[1:02 - 1:12] Doubt: percussion stops, dark suspended pad, a question
[1:12 - 1:29] Pulse and warm bass return, patient driving arpeggio, tightening
[1:29 - 1:40] The biggest section: full rhythm, wide pads, rising to a peak at 1:39
[1:40 - 1:49] Everything drops away to an intimate quiet pad and one slow pulse
[1:49 - 2:02] A final majestic low hit at 1:49, warm resolving chord, long clean fade to silence"""
def go(k):
    b=dict(model="lyria-4",input=P,response_format=dict(type="audio",mime_type="audio/wav"))
    try: r=json.load(U.urlopen(U.Request("https://generativelanguage.googleapis.com/v1beta/interactions",json.dumps(b).encode(),{"Content-Type":"application/json","Api-Revision":"2026-05-20","x-goog-api-key":K}),timeout=290))
    except Exception as e: return k,repr(e)[:200],getattr(e,"read",lambda:b"")()[:300]
    a=[c for s in r.get("steps",[]) for c in s.get("content",[]) if c.get("type")=="audio"]
    if not a: return k,"NOAUDIO"
    open(f"music/v{k}.wav","wb").write(base64.b64decode(a[-1]["data"])); return k,"OK"
for r in ThreadPoolExecutor(3).map(go,sys.argv[1:]): print(*r,flush=True)
