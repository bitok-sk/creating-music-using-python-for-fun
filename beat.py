import wave, math, struct, random
sr = 44100

def kick(dur=0.18):
    out = []
    for i in range(int(sr*dur)):
        t = i/sr
        freq = 160*math.exp(-t*35)+40
        v = 1.0*math.exp(-t*12)
        out.append(int(v*32767*math.sin(2*math.pi*freq*t)))
    return out

def hihat(dur=0.05):
    out = []
    for i in range(int(sr*dur)):
        t = i/sr
        v = 0.3*math.exp(-t*40)
        out.append(int(v*32767*random.uniform(-1,1)))
    return out

# 4 seconds of beat only
total = int(sr*4)
beat = [0]*total
for start in range(0, total, int(sr*0.468)):
    k = kick(0.18)
    for j, kv in enumerate(k):
        if start+j < total:
            beat[start+j] += kv
for start in range(int(sr*0.234), total, int(sr*0.468)):
    h = hihat(0.05)
    for j, hv in enumerate(h):
        if start+j < total:
            beat[start+j] += hv

# Clamp
final = []
for v in beat:
    if v>32767: v=32767
    if v<-32768: v=-32768
    final.append(v)

with wave.open("beat_only.wav","w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(b''.join(struct.pack('<h', s) for s in final))
print("DONE beat_only.wav")