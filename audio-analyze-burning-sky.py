#!/usr/bin/env python3
"""Offline audio analysis for Burning Sky -> burning-sky-driver.json (30 fps frame grid).

Extracts:
  * track duration, BPM, beat & bar grid (beatPhase, barIndex, beatInBar, isDownbeat)
  * sub-bass / low-mid / mid / high band envelopes (0..1, smoothed)
  * kick / snare / hi-hat onset tracks with fast-attack / slow-release envelopes
    (1-frame attack; release ~220 ms kick, ~120 ms snare, ~70 ms hat)
  * section segmentation (intro / verse / buildup / drop / breakdown / outro) + sectionEnergy
  * best ~24 s buildup -> main drop preview window
"""
import json
import numpy as np, librosa

SRC = '/workspace/shadeson/mp3/burning-sky.mp3'
OUT = '/workspace/mv-burning-sky-v1/burning-sky-driver.json'
FPS = 30
SR = 22050
HOP_HI = 220                      # ~100 Hz analysis grid for onset timing
NFFT = 2048

y, sr = librosa.load(SRC, sr=SR, mono=True)
dur = len(y) / sr
N = int(round(dur * FPS))
t30 = np.arange(N) / FPS

S_hi = np.abs(librosa.stft(y, n_fft=NFFT, hop_length=HOP_HI))
fr_hi = librosa.fft_frequencies(sr=sr, n_fft=NFFT)
t_hi = np.arange(S_hi.shape[1]) * HOP_HI / sr
FPS_HI = sr / HOP_HI

def to30(x):
    x = np.asarray(x)
    if x.ndim == 2:
        return np.stack([np.interp(t30, t_hi[:x.shape[1]], row) for row in x])
    return np.interp(t30, t_hi[:len(x)], x)

def band(Sx, lo, hi):
    m = (fr_hi >= lo) & (fr_hi < hi)
    return np.sqrt((Sx[m] ** 2).sum(0))

def flux(Sx, lo, hi):
    m = (fr_hi >= lo) & (fr_hi < hi)
    L = np.log1p(10 * Sx[m])
    d = np.maximum(np.diff(L, axis=1), 0).sum(0)
    d = np.concatenate([[0], d])
    return np.convolve(d, np.ones(3) / 3, 'same')

def norm01(x, lo=5, hi=98):
    a, b = np.percentile(x, lo), np.percentile(x, hi)
    return np.clip((x - a) / max(b - a, 1e-9), 0, 1)

def smooth(x, att, rel, fps=FPS):
    ca, cr = np.exp(-1 / (att * fps)), np.exp(-1 / (rel * fps))
    out = np.empty_like(x); v = x[0]
    for i, xi in enumerate(x):
        c = ca if xi > v else cr
        v = c * v + (1 - c) * xi
        out[i] = v
    return out

# ---- bands ------------------------------------------------------------------------------------------------------
bands = {
    'sub': smooth(norm01(to30(band(S_hi, 20, 80))), 0.03, 0.16),
    'lowMid': smooth(norm01(to30(band(S_hi, 80, 250))), 0.03, 0.16),
    'mid': smooth(norm01(to30(band(S_hi, 250, 2000))), 0.04, 0.18),
    'high': smooth(norm01(to30(band(S_hi, 2000, 11000))), 0.03, 0.14),
}
rms_n = smooth(norm01(to30(librosa.feature.rms(S=S_hi)[0])), 0.05, 0.25)
sub_hi = band(S_hi, 30, 110)
sub_hi_n = sub_hi / np.percentile(sub_hi, 95)

# ---- beat grid (librosa tracker, high time resolution) ----------------------------------------------------------
oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP_HI)
tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=HOP_HI, start_bpm=150, tightness=400)
tempo = float(np.atleast_1d(tempo)[0])
bt = librosa.frames_to_time(beats, sr=sr, hop_length=HOP_HI)
ibi = np.diff(bt)
period = float(np.median(ibi))
bpm = 60.0 / period
# rigid grid: fit phase on tracked beats (they follow local timing; median ibi gives the period)
k = np.arange(len(bt))
# linear fit beat index -> time
A = np.vstack([k, np.ones_like(k)]).T
(slope, phase0), *_ = np.linalg.lstsq(A, bt, rcond=None)
period = float(slope); bpm = 60.0 / period
grid = phase0 + period * np.arange(-2, int(dur / period) + 3)
grid = grid[(grid >= -period) & (grid <= dur + period)]

# ---- onsets -----------------------------------------------------------------------------------------------------
_, P = librosa.decompose.hpss(S_hi, margin=(1.0, 3.0))

def pick(fl, wait_s, rel):
    w = max(1, int(wait_s * FPS_HI))
    pk = librosa.util.peak_pick(fl, pre_max=6, post_max=6, pre_avg=20, post_avg=20,
                                delta=rel * np.percentile(fl, 99), wait=w)
    return pk, fl[pk]

kf = flux(S_hi, 30, 110)
kpk, kst = pick(kf, 0.14, 0.22)
kt = kpk * HOP_HI / sr
# kick = low onset followed by real sub energy (filters low-band noise in bass-less sections)
k_after = np.array([sub_hi_n[min(len(sub_hi_n) - 1, p + 4)] for p in kpk])
km = k_after > 0.35
kt, kst, k_after = kt[km], kst[km], k_after[km]
# one kick per hit: merge candidates closer than 0.27 s (~2/3 beat), keeping the one with more sub energy after it
mk_t, mk_s, mk_a = [], [], []
for tt_, ss_, aa_ in zip(kt, kst, k_after):
    if mk_t and tt_ - mk_t[-1] < 0.27:
        if aa_ > mk_a[-1]:
            mk_t[-1], mk_s[-1], mk_a[-1] = tt_, ss_, aa_
        continue
    mk_t.append(tt_); mk_s.append(ss_); mk_a.append(aa_)
kt, kst, k_after = np.array(mk_t), np.array(mk_s), np.array(mk_a)
kstr = np.clip(0.55 * kst / max(np.percentile(kst, 95), 1e-9) + 0.45 * np.clip(k_after, 0, 1.2), 0, 1.2) if len(kst) else kst

mf = flux(P, 180, 2500)
mpk, mst = pick(mf, 0.10, 0.18)
mt = mpk * HOP_HI / sr
# snare/clap = percussive mid onset that is not a kick (kicks are broadband)
def near_any(ts, ref, tol):
    if len(ref) == 0: return np.zeros(len(ts), bool)
    d = np.abs(ts[:, None] - ref[None]).min(1)
    return d <= tol
sm = ~near_any(mt, kt, 0.06)
# keep the stronger half-ish: snares are the accented percussive hits, drop weak ghost notes
st_rel = mst / max(np.percentile(mst, 95), 1e-9)
sm &= st_rel > 0.45
st, sstr = mt[sm], np.clip(st_rel[sm], 0, 1.2)

hf = flux(P, 6000, 11000)
hpk, hst = pick(hf, 0.06, 0.15)
ht = hpk * HOP_HI / sr
h_rel = hst / max(np.percentile(hst, 95), 1e-9)
hm = (h_rel > 0.22)
ht, hstr = ht[hm], np.clip(h_rel[hm], 0, 1.2)

def hit_env(times, strength, decay_s):
    e = np.zeros(N)
    idx = np.round(times * FPS).astype(int)
    for i, a in zip(idx, strength):
        if i < 0 or i >= N: continue
        for j in range(i, min(N, i + int(decay_s * FPS * 6) + 1)):
            d = j - i
            v = a if d == 0 else a * np.exp(-d / (decay_s * FPS))   # instant attack on the hit frame
            e[j] = max(e[j], v)
    return np.clip(e, 0, 1)

kick_env = hit_env(kt, kstr, 0.22)
snare_env = hit_env(st, sstr, 0.12)
hat_env = hit_env(ht, hstr, 0.07)

# ---- bars / downbeat --------------------------------------------------------------------------------------------
beat_pos = (t30 - phase0) / period
beat_index = np.floor(beat_pos + 1e-6).astype(int)
beat_phase = np.clip(beat_pos - beat_index, 0, 0.9999)
# downbeat phase: bar phase whose beat carries the strongest kick energy
kick_at = np.zeros(len(grid))
for gi, g in enumerate(grid):
    sel = (kt >= g - 0.05) & (kt <= g + 0.05)
    kick_at[gi] = kstr[sel].max() if sel.any() else 0
# grid index relative to beat_index: grid[gi] corresponds to beat number gi-2 (since grid starts at phase0-2*period)
scores = []
for off in range(4):
    vals = []
    for gi, g in enumerate(grid):
        bnum = gi - 2
        if (bnum - off) % 4 == 0:
            vals.append(kick_at[gi])
    scores.append(float(np.mean(vals)) if vals else 0)
down_off = int(np.argmax(scores))
bar_index = np.floor((beat_index - down_off) / 4).astype(int)
beat_in_bar = np.mod(beat_index - down_off, 4).astype(int)
is_downbeat = np.zeros(N, int)
is_downbeat[1:] = (np.diff(bar_index) > 0).astype(int)
if beat_in_bar[0] == 0 and beat_phase[0] < 0.05: is_downbeat[0] = 1
bar_phase = (beat_in_bar + beat_phase) / 4.0
db_frames = np.where(is_downbeat == 1)[0]

# ---- sections ---------------------------------------------------------------------------------------------------
mfcc = librosa.feature.mfcc(S=librosa.amplitude_to_db(S_hi), n_mfcc=13)
chroma = librosa.feature.chroma_stft(S=S_hi ** 2, sr=sr)
feat = np.vstack([
    librosa.util.normalize(to30(mfcc), axis=1),
    to30(chroma),
    bands['sub'][None] * 3, bands['lowMid'][None] * 2, rms_n[None] * 3])
bframes = np.unique(np.clip(np.round(grid * FPS).astype(int), 0, N - 1))
fsync = librosa.util.sync(feat, bframes, aggregate=np.median)
bounds_sync = librosa.segment.agglomerative(fsync, 14)
bf = [0] + [int(bframes[min(b, len(bframes) - 1)]) for b in bounds_sync if 0 < b < len(bframes)] + [N]
snapped = [0]
for b in sorted(set(bf))[1:-1]:
    if len(db_frames):
        b = int(db_frames[np.argmin(np.abs(db_frames - b))])
    if b - snapped[-1] >= 3 * FPS and N - b >= 2 * FPS:
        snapped.append(b)
snapped.append(N)

segs = []
for a, b in zip(snapped[:-1], snapped[1:]):
    segs.append(dict(f0=a, f1=b, t0=a / FPS, t1=b / FPS, rms=float(rms_n[a:b].mean()),
                     sub=float(bands['sub'][a:b].mean()), low=float(bands['lowMid'][a:b].mean())))
energy = np.array([0.45 * s['rms'] + 0.40 * s['sub'] + 0.15 * s['low'] for s in segs])
emax = energy.max()
n = len(segs)
labels = []
first_drop_seen = False
for i, s in enumerate(segs):
    e = energy[i] / emax
    if i == 0:
        lab = 'intro'
    elif e >= 0.78 and s['sub'] > 0.45:
        lab = 'drop'
    elif s['t1'] > dur - 10 and e < 0.8:
        lab = 'outro'
    elif e < 0.55 and s['sub'] < 0.30:
        lab = 'breakdown'   # fixed below if it precedes the first drop
    else:
        lab = 'verse'
    labels.append(lab)
first_drop = next((i for i, l in enumerate(labels) if l == 'drop'), n)
for i in range(first_drop):
    if labels[i] == 'breakdown':
        labels[i] = 'intro' if segs[i]['t0'] < 6 else 'verse'
# last drop -> everything after that is outro-ish if energy declines
last_drop = max([i for i, l in enumerate(labels) if l == 'drop'], default=-1)
for i in range(last_drop + 1, n):
    if labels[i] in ('verse', 'breakdown') and energy[i] / emax < 0.7:
        labels[i] = 'outro'
for i in range(n - 1):
    if labels[i + 1] == 'drop' and labels[i] not in ('drop', 'intro') and (segs[i]['t1'] - segs[i]['t0']) <= 20:
        labels[i] = 'buildup'

sections = []
for i, s in enumerate(segs):
    if sections and sections[-1]['label'] == labels[i]:
        sections[-1]['end'] = round(s['t1'], 3); sections[-1]['f1'] = s['f1']
    else:
        sections.append(dict(label=labels[i], start=round(s['t0'], 3), end=round(s['t1'], 3), f0=s['f0'], f1=s['f1']))

SEC_ID = {'intro': 0, 'verse': 1, 'buildup': 2, 'drop': 3, 'breakdown': 4, 'outro': 5}
sec_label = np.empty(N, dtype=object); sec_prog = np.zeros(N)
for s in sections:
    sec_label[s['f0']:s['f1']] = s['label']
    L = max(1, s['f1'] - s['f0'])
    sec_prog[s['f0']:s['f1']] = np.arange(L) / L
section_energy = smooth(0.55 * rms_n + 0.45 * bands['sub'], 0.45, 0.7)

drops = [s for s in sections if s['label'] == 'drop']
main_drop = max(drops, key=lambda s: float(bands['sub'][s['f0']:s['f1']].mean()))
win_start = max(0.0, main_drop['start'] - 11.0)
if len(db_frames):
    win_start = float(db_frames[np.argmin(np.abs(db_frames / FPS - win_start))] / FPS)
win_end = min(dur, win_start + 24.0)

r4 = lambda a: [round(float(v), 4) for v in a]
driver = dict(
    track='Burning Sky', source=SRC, fps=FPS, frameCount=N, duration=round(dur, 3),
    bpm=round(bpm, 3), librosaTempo=round(tempo, 3), beatPeriod=round(period, 5),
    firstBeat=round(float(phase0), 4), downbeatOffset=down_off, beatsPerBar=4,
    sections=sections,
    preview=dict(start=round(win_start, 3), end=round(win_end, 3), duration=round(win_end - win_start, 3),
                 mainDropStart=main_drop['start']),
    kicks=[round(float(v), 3) for v in kt], snares=[round(float(v), 3) for v in st], hats=[round(float(v), 3) for v in ht],
    frames=dict(
        t=r4(t30),
        sub=r4(bands['sub']), lowMid=r4(bands['lowMid']), mid=r4(bands['mid']), high=r4(bands['high']), rms=r4(rms_n),
        kick=r4(kick_env), snare=r4(snare_env), hat=r4(hat_env),
        beatPhase=r4(beat_phase), barPhase=r4(bar_phase),
        barIndex=[int(v) for v in bar_index], beatInBar=[int(v) for v in beat_in_bar],
        isDownbeat=[int(v) for v in is_downbeat],
        section=[str(v) for v in sec_label], sectionId=[SEC_ID[str(v)] for v in sec_label],
        sectionProgress=r4(sec_prog), sectionEnergy=r4(section_energy),
    ),
)
json.dump(driver, open(OUT, 'w'), separators=(',', ':'))
print('wrote', OUT, 'frames', N, 'bpm', round(bpm, 3), 'period', round(period, 5), 'phase0', round(float(phase0), 3),
      'downbeat off', down_off, 'scores', np.round(scores, 3))
for s in sections:
    a, b = s['f0'], s['f1']
    print(f"{s['label']:10s} {s['start']:7.2f} - {s['end']:7.2f}  rms {rms_n[a:b].mean():.2f} sub {bands['sub'][a:b].mean():.2f} "
          f"kicks {int(((kt>=s['start'])&(kt<s['end'])).sum())}")
print('kicks', len(kt), 'snares', len(st), 'hats', len(ht))
for nm, e in [('kick', kick_env), ('snare', snare_env), ('hat', hat_env)]:
    print(nm, 'mean %.3f frac>0.3 %.3f' % (e.mean(), (e > 0.3).mean()))
print('preview', driver['preview'])
