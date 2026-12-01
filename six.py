import wave, math, struct, random

sr = 44100
print("Making Without You - Avicii Style...")

# === MIXER - Avicii Style ===
VOICE_VOL = 0.55  # Voice QUIETER now - was 0.9, too loud
BEAT_VOL = 1.4    # Beat MUCH LOUDER - was 1.0
BASS_VOL = 0.7
# ============================

# 1. READ VOICE
with wave.open("voice.wav", "rb") as w:
    n_channels = w.getnchannels()
    orig_sr = w.getframerate()
    raw = w.readframes(w.getnframes())
    print(f"Voice: {orig_sr} Hz")

voice_raw = []
if n_channels == 2:
    for i in range(0, len(raw), 4):
        voice_raw.append(struct.unpack('<h', raw[i:i+2])[0])
else:
    for i in range(0, len(raw), 2):
        voice_raw.append(struct.unpack('<h', raw[i:i+2])[0])

# 2. FIX PITCH - Resample
voice = []
if orig_sr != sr:
    ratio = orig_sr / sr
    new_len = int(len(voice_raw) / ratio)
    for i in range(new_len):
        pos = i * ratio
        idx = int(pos)
        frac = pos - idx
        if idx + 1 < len(voice_raw):
            val = voice_raw[idx] * (1-frac) + voice_raw[idx+1] * frac
        else:
            val = voice_raw[idx]
        voice.append(int(val))
else:
    voice = voice_raw

# Normalize voice
max_v = max(abs(v) for v in voice) if voice else 1
voice_clean = [int(v / max_v * 26000 * VOICE_VOL) for v in voice]

# 3. BEAT FOR "WITHOUT YOU" - 128 BPM Avicii
# Without You chords: E - B - C#m - A
# Bass notes for those chords:
bass_notes = [130.81, 196.00, 220.00, 174.61] # C, G, A, F # E, B, C#, A - low

def kick(dur=0.18):
    out = []
    for i in range(int(sr * dur)):
        t = i / sr
        freq = 160 * math.exp(-t * 35) + 40
        v = 1.0 * math.exp(-t * 12)
        out.append(int(v * 32767 * math.sin(2 * math.pi * freq * t)))
    return out

def hihat(dur=0.05):
    # TSS sound - random noise, high
    out = []
    for i in range(int(sr * dur)):
        t = i / sr
        v = 0.25 * math.exp(-t * 40)
        out.append(int(v * 32767 * random.uniform(-1, 1)))
    return out

def clap(dur=0.15):
    # Clap - burst of noise
    out = []
    for i in range(int(sr * dur)):
        t = i / sr
        v = 0.5 * math.exp(-t * 20)
        # Add 3 bursts for clap feeling
        burst = 1.0
        if 0.02 < t < 0.04: burst = 0.5
        if 0.06 < t < 0.08: burst = 0.8
        out.append(int(v * burst * 32767 * random.uniform(-1, 1)))
    return out

def bass_note(freq, dur):
    out = []
    for i in range(int(sr * dur)):
        t = i / sr
        v = BASS_VOL * math.exp(-t * 2)
        out.append(int(v * 32767 * math.sin(2 * math.pi * freq * t)))
    return out

# Total length = 2 sec intro + voice length
intro_len = int(sr * 2.0)  # 2 seconds beat only
total_len = intro_len + len(voice_clean)
print(f"Total song: {total_len/sr:.1f} sec (2 sec beat intro + your voice)")

# Build beat for full length
beat = [0] * total_len
# Kick: Every 0.468 sec (128 BPM - Avicii tempo)
kick_step = int(sr * 0.468)
for start in range(0, total_len, kick_step):
    k = kick(0.18)
    for j, kv in enumerate(k):
        if start + j < total_len:
            beat[start + j] += kv

# Hi-Hat: Every 0.234 sec (off-beat) - TSS TSS TSS
hat_step = int(sr * 0.234)
for start in range(hat_step, total_len, hat_step * 2):
    h = hihat(0.05)
    for j, hv in enumerate(h):
        if start + j < total_len:
            beat[start + j] += hv

# Clap: Every 0.936 sec (on 2 and 4) - like Without You
clap_step = int(sr * 0.936)
for start in range(clap_step, total_len, clap_step * 2):
    c = clap(0.15)
    for j, cv in enumerate(c):
        if start + j < total_len:
            beat[start + j] += cv

# Bass: Change every 1.87 sec (4 beats) - E B C# A
bass_step = int(sr * 1.87)
idx = 0
for start in range(0, total_len, bass_step):
    b = bass_note(bass_notes[idx % 4], 1.87)
    for j, bv in enumerate(b):
        if start + j < total_len:
            beat[start + j] += bv
    idx += 1

# 4. MIX - Beat Intro + Voice After
final = []
for i in range(total_len):
    # Voice only starts after intro
    v = 0
    if i >= intro_len:
        v = voice_clean[i - intro_len]
    b = int(beat[i] * BEAT_VOL * 0.5)
    # Mix: Beat 60%, Voice 40% - so you HEAR beat
    val = int(v * 0.6 + b * 0.8)
    if val > 32767: val = 32767
    if val < -32768: val = -32768
    final.append(val)

with wave.open("without_you_my_version.wav", "w") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(sr)
    w.writeframes(b''.join(struct.pack('<h', s) for s in final))

print("DONE! Saved as without_you_my_version.wav")
print("Listen: First 2 sec = BEAT ONLY, then your voice comes in!")