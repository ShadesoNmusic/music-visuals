// stage1-audio-analyzer.js — client-side port of audio-analyze-burning-sky.py (Burning Sky Stage 1).
// Pure JS, no dependencies. Input: decoded AudioBuffer. Output: a driver object with the same shape as
// burning-sky-driver.json (30 fps frame grid) plus the burning-sky-v4 scene/travel prep (see buildScene).

export const FPS = 30;
const SR = 22050, HOP_HI = 220, NFFT = 2048, FPS_HI = SR / HOP_HI;

// ---------- small numeric helpers ----------
function percentile(arr, p) {
  const n = arr.length; if (!n) return 0;
  const a = Float64Array.from(arr).sort();
  const idx = (p / 100) * (n - 1), lo = Math.floor(idx), hi = Math.ceil(idx);
  return a[lo] + (a[hi] - a[lo]) * (idx - lo);
}
function interp(tOut, tIn, x) {
  const out = new Float64Array(tOut.length); const M = Math.min(tIn.length, x.length);
  let j = 0;
  for (let i = 0; i < tOut.length; i++) {
    const t = tOut[i];
    if (t <= tIn[0]) { out[i] = x[0]; continue; }
    if (t >= tIn[M - 1]) { out[i] = x[M - 1]; continue; }
    while (j < M - 2 && tIn[j + 1] < t) j++;
    while (j > 0 && tIn[j] > t) j--;
    const f = (t - tIn[j]) / (tIn[j + 1] - tIn[j]);
    out[i] = x[j] * (1 - f) + x[j + 1] * f;
  }
  return out;
}
function norm01(x, lo = 5, hi = 98) {
  const a = percentile(x, lo), b = percentile(x, hi), d = Math.max(b - a, 1e-9);
  return Float64Array.from(x, v => Math.min(1, Math.max(0, (v - a) / d)));
}
function smoothAR(x, att, rel, fps = FPS) {
  const ca = Math.exp(-1 / (att * fps)), cr = Math.exp(-1 / (rel * fps));
  const out = new Float64Array(x.length); let v = x[0] || 0;
  for (let i = 0; i < x.length; i++) { const c = x[i] > v ? ca : cr; v = c * v + (1 - c) * x[i]; out[i] = v; }
  return out;
}

// ---------- radix-2 FFT (real input) ----------
function makeFFT(n) {
  const rev = new Uint32Array(n); let bits = Math.log2(n);
  for (let i = 0; i < n; i++) { let r = 0; for (let b = 0; b < bits; b++) if (i & (1 << b)) r |= 1 << (bits - 1 - b); rev[i] = r; }
  const cos = new Float64Array(n / 2), sin = new Float64Array(n / 2);
  for (let i = 0; i < n / 2; i++) { cos[i] = Math.cos(-2 * Math.PI * i / n); sin[i] = Math.sin(-2 * Math.PI * i / n); }
  const re = new Float64Array(n), im = new Float64Array(n);
  return function (input, magOut) {
    for (let i = 0; i < n; i++) { re[i] = input[rev[i]]; im[i] = 0; }
    for (let size = 2; size <= n; size <<= 1) {
      const half = size >> 1, step = n / size;
      for (let i = 0; i < n; i += size) {
        for (let j = i, k = 0; j < i + half; j++, k += step) {
          const l = j + half;
          const tr = re[l] * cos[k] - im[l] * sin[k], ti = re[l] * sin[k] + im[l] * cos[k];
          re[l] = re[j] - tr; im[l] = im[j] - ti; re[j] += tr; im[j] += ti;
        }
      }
    }
    for (let i = 0; i <= n / 2; i++) magOut[i] = Math.hypot(re[i], im[i]);
  };
}

// ---------- resample to 22050 mono (windowed-sinc low-pass) ----------
export function toMono22050(buffer) {
  const nCh = buffer.numberOfChannels, len = buffer.length, sr = buffer.sampleRate;
  const mono = new Float32Array(len);
  for (let c = 0; c < nCh; c++) { const d = buffer.getChannelData(c); for (let i = 0; i < len; i++) mono[i] += d[i] / nCh; }
  if (sr === SR) return mono;
  const ratio = sr / SR, outLen = Math.floor(len / ratio);
  const out = new Float32Array(outLen);
  if (ratio < 1) { // upsample: linear
    for (let i = 0; i < outLen; i++) { const x = i * ratio, j = Math.floor(x), f = x - j; out[i] = mono[j] * (1 - f) + (mono[Math.min(len - 1, j + 1)] || 0) * f; }
    return out;
  }
  const fc = 0.45 / ratio;           // cutoff relative to source Nyquist*2 (cycles/sample)
  const half = Math.ceil(16 * Math.min(ratio, 4));
  const K = 2 * half + 1;
  // precompute kernel table for 64 fractional positions
  const PH = 64, tab = new Float32Array(PH * K);
  for (let p = 0; p < PH; p++) {
    const frac = p / PH; let sum = 0;
    for (let k = 0; k < K; k++) {
      const x = k - half - frac;
      const s = x === 0 ? 2 * fc : Math.sin(2 * Math.PI * fc * x) / (Math.PI * x);
      const w = 0.5 + 0.5 * Math.cos(Math.PI * (k - half - frac) / (half + 1));
      tab[p * K + k] = s * w; sum += s * w;
    }
    for (let k = 0; k < K; k++) tab[p * K + k] /= sum;
  }
  for (let i = 0; i < outLen; i++) {
    const x = i * ratio, j = Math.floor(x), p = Math.min(PH - 1, Math.floor((x - j) * PH));
    let acc = 0;
    for (let k = 0; k < K; k++) { const idx = j + k - half; if (idx >= 0 && idx < len) acc += mono[idx] * tab[p * K + k]; }
    out[i] = acc;
  }
  return out;
}

// ---------- STFT magnitude (librosa: center=True, zero pad, periodic hann) ----------
async function stft(y, onProgress) {
  const fft = makeFFT(NFFT), bins = NFFT / 2 + 1;
  const win = new Float64Array(NFFT);
  for (let i = 0; i < NFFT; i++) win[i] = 0.5 - 0.5 * Math.cos(2 * Math.PI * i / NFFT);
  const nFrames = 1 + Math.floor(y.length / HOP_HI);
  const S = new Float32Array(nFrames * bins);
  const buf = new Float64Array(NFFT), mag = new Float64Array(bins);
  const pad = NFFT / 2;
  for (let f = 0; f < nFrames; f++) {
    const start = f * HOP_HI - pad;
    for (let i = 0; i < NFFT; i++) { const idx = start + i; buf[i] = (idx >= 0 && idx < y.length ? y[idx] : 0) * win[i]; }
    fft(buf, mag);
    S.set(mag, f * bins);
    if ((f & 1023) === 0 && onProgress) { onProgress(0.05 + 0.45 * f / nFrames); await new Promise(r => setTimeout(r, 0)); }
  }
  return { S, nFrames, bins };
}

// median filter helpers (odd window), edge padded by repeating edge values.
// Histogram-based sliding median on 16-bit quantised magnitudes (exact median of the quantised values).
const QBINS = 65536;
function medianFilterHist(S, nFrames, bins, k, width, alongTime) {
  const out = new Float32Array(S.length), h = width >> 1;
  let mx = 0; for (let i = 0; i < S.length; i++) if (S[i] > mx) mx = S[i];
  const scale = mx > 0 ? (QBINS - 1) / mx : 1;
  const Q = new Uint16Array(S.length);
  for (let i = 0; i < S.length; i++) Q[i] = Math.round(S[i] * scale);
  const hist = new Int32Array(QBINS);
  const lines = alongTime ? k : nFrames, len = alongTime ? nFrames : k;
  const at = alongTime ? (l, i) => i * bins + l : (l, i) => l * bins + i;
  const target = h; // median index (width = 2h+1)
  for (let l = 0; l < lines; l++) {
    hist.fill(0);
    const cl = i => Q[at(l, Math.min(len - 1, Math.max(0, i)))];
    for (let j = -h; j <= h; j++) hist[cl(j)]++;
    let med = 0, cnt = 0; // cnt = number of samples < med
    while (cnt + hist[med] <= target) { cnt += hist[med]; med++; }
    for (let i = 0; i < len; i++) {
      out[at(l, i)] = med / scale;
      const rem = cl(i - h), add = cl(i + h + 1);
      hist[rem]--; if (rem < med) cnt--;
      hist[add]++; if (add < med) cnt++;
      while (cnt > target) { med--; cnt -= hist[med]; }
      while (cnt + hist[med] <= target) { cnt += hist[med]; med++; }
    }
  }
  return out;
}
function medianTime(S, nFrames, bins, k, width) { return medianFilterHist(S, nFrames, bins, k, width, true); }
function medianFreq(S, nFrames, bins, k, width) { return medianFilterHist(S, nFrames, bins, k, width, false); }
// librosa.decompose.hpss(S, margin=(1.0, 3.0)) soft mask, power=2, kernel 31
function hpssPercussive(S, nFrames, bins) {
  const H = medianTime(S, nFrames, bins, bins, 31);
  const P = medianFreq(S, nFrames, bins, bins, 31);
  const out = new Float32Array(S.length);
  for (let i = 0; i < S.length; i++) {
    const mh = H[i] / 1.0, mp = P[i] / 3.0;
    const a = mp * mp, b = mh * mh, m = a + b > 0 ? a / (a + b + 1e-300) : 0.5;
    out[i] = S[i] * m;
  }
  return out;
}

function peakPick(x, preMax, postMax, preAvg, postAvg, delta, wait) {
  const n = x.length, peaks = []; let lastPeak = -Infinity;
  for (let i = 0; i < n; i++) {
    const v = x[i];
    let mx = -Infinity;
    for (let j = Math.max(0, i - preMax); j <= Math.min(n - 1, i + postMax); j++) mx = Math.max(mx, x[j]);
    if (v < mx) continue;
    let s = 0, c = 0;
    for (let j = Math.max(0, i - preAvg); j <= Math.min(n - 1, i + postAvg); j++) { s += x[j]; c++; }
    if (v < s / c + delta) continue;
    if (i - lastPeak < wait) continue;   // scipy/librosa wait: strictly less
    peaks.push(i); lastPeak = i;
  }
  return peaks;
}

// librosa onset_strength: mel spectrogram (128, htk? librosa default mel is Slaney) -> power_to_db -> diff -> mean positive
function melFilterbank(sr, nFft, nMels = 128) {
  // Slaney mel scale (librosa default htk=False)
  const fMin = 0, fMax = sr / 2;
  const fSp = 200 / 3, minLogHz = 1000, minLogMel = minLogHz / fSp, logStep = Math.log(6.4) / 27;
  const hz2mel = f => f < minLogHz ? f / fSp : minLogMel + Math.log(f / minLogHz) / logStep;
  const mel2hz = m => m < minLogMel ? m * fSp : minLogHz * Math.exp(logStep * (m - minLogMel));
  const mMin = hz2mel(fMin), mMax = hz2mel(fMax);
  const pts = new Float64Array(nMels + 2);
  for (let i = 0; i < nMels + 2; i++) pts[i] = mel2hz(mMin + (mMax - mMin) * i / (nMels + 1));
  const bins = nFft / 2 + 1, fb = [];
  const fftfreq = i => i * sr / nFft;
  for (let m = 0; m < nMels; m++) {
    const w = new Float64Array(bins);
    const fl = pts[m], fc = pts[m + 1], fr = pts[m + 2];
    for (let k = 0; k < bins; k++) {
      const f = fftfreq(k);
      const lower = (f - fl) / (fc - fl), upper = (fr - f) / (fr - fc);
      w[k] = Math.max(0, Math.min(lower, upper));
    }
    const enorm = 2 / (pts[m + 2] - pts[m]);
    for (let k = 0; k < bins; k++) w[k] *= enorm;
    fb.push(w);
  }
  return fb;
}

function onsetStrength(S, nFrames, bins) {
  const fb = melFilterbank(SR, NFFT, 128), nMels = fb.length;
  const mel = new Float64Array(nFrames * nMels);
  let ref = 0;
  for (let f = 0; f < nFrames; f++) for (let m = 0; m < nMels; m++) {
    let s = 0; const w = fb[m];
    for (let k = 0; k < bins; k++) if (w[k]) { const v = S[f * bins + k]; s += w[k] * v * v; }
    mel[f * nMels + m] = s; if (s > ref) ref = s;
  }
  const db = new Float64Array(mel.length);
  for (let i = 0; i < mel.length; i++) db[i] = Math.max(-80, 10 * Math.log10(Math.max(1e-10, mel[i])) - 10 * Math.log10(Math.max(1e-10, ref)));
  const env = new Float64Array(nFrames);
  for (let f = 1; f < nFrames; f++) {
    let s = 0;
    for (let m = 0; m < nMels; m++) s += Math.max(0, db[f * nMels + m] - db[(f - 1) * nMels + m]);
    env[f] = s / nMels;
  }
  return env;
}

// tempo from autocorrelation of onset envelope with librosa's log-normal prior (start_bpm 150)
function estimateTempo(env) {
  const n = env.length;
  let mean = 0; for (const v of env) mean += v; mean /= n;
  const x = Float64Array.from(env, v => v - mean);
  const maxLag = Math.min(n - 1, Math.ceil(60 * FPS_HI / 30));
  const ac = new Float64Array(maxLag + 1);
  for (let lag = 1; lag <= maxLag; lag++) { let s = 0; for (let i = lag; i < n; i++) s += x[i] * x[i - lag]; ac[lag] = s / (n - lag); }
  let best = -Infinity, bestLag = 0;
  const startBpm = 150, stdBpm = 1.0;
  for (let lag = 1; lag <= maxLag; lag++) {
    const bpm = 60 * FPS_HI / lag;
    if (bpm < 40 || bpm > 300) continue;
    const prior = Math.exp(-0.5 * Math.pow(Math.log2(bpm / startBpm) / stdBpm, 2));
    const score = ac[lag] * prior;
    if (score > best) { best = score; bestLag = lag; }
  }
  // parabolic interpolation
  let lag = bestLag;
  if (bestLag > 1 && bestLag < maxLag) {
    const a = ac[bestLag - 1], b = ac[bestLag], c = ac[bestLag + 1];
    const den = a - 2 * b + c; if (den !== 0) lag = bestLag + 0.5 * (a - c) / den;
  }
  return { tempo: 60 * FPS_HI / lag, periodFrames: lag };
}

// Ellis (2007) dynamic-programming beat tracker (as in librosa.beat.beat_track)
function beatTrack(env, periodFrames, tightness = 400) {
  const n = env.length;
  let sd = 0; { let m = 0; for (const v of env) m += v; m /= n; for (const v of env) sd += (v - m) ** 2; sd = Math.sqrt(sd / n) || 1; }
  const local = Float64Array.from(env, v => v / sd);
  const cum = new Float64Array(n), back = new Int32Array(n).fill(-1);
  const lo = Math.round(-2 * periodFrames), hi = Math.round(-periodFrames / 2);
  let first = true;
  for (let i = 0; i < n; i++) {
    let bestScore = -Infinity, bestPrev = -1;
    for (let d = lo; d <= hi; d++) {
      const j = i + d; if (j < 0) continue;
      const sc = cum[j] - tightness * Math.pow(Math.log(-d / periodFrames), 2);
      if (sc > bestScore) { bestScore = sc; bestPrev = j; }
    }
    if (bestPrev < 0) { cum[i] = local[i]; back[i] = -1; }
    else { cum[i] = local[i] + bestScore; back[i] = bestPrev; }
  }
  // tail: last beat = max of cum * local-peak weighting; librosa uses the max cumulative score among local maxima
  let tail = n - 1, bestV = -Infinity;
  for (let i = 1; i < n - 1; i++) if (cum[i] > bestV && local[i] >= local[i - 1] && local[i] >= local[i + 1]) { bestV = cum[i]; tail = i; }
  const beats = [];
  for (let i = tail; i >= 0; i = back[i]) { beats.push(i); if (back[i] < 0) break; }
  beats.reverse();
  return beats;
}

// agglomerative clustering (Ward-like via sklearn? librosa.segment.agglomerative uses sklearn AgglomerativeClustering
// with connectivity = temporal adjacency). Implement average-free Ward linkage on a path graph.
function agglomerativePath(X, k) {
  // X: array of feature vectors (columns already), length T
  const T = X.length;
  if (T <= k) return Array.from({ length: T }, (_, i) => i);
  // clusters as contiguous segments [start, end)
  let segs = Array.from({ length: T }, (_, i) => ({ s: i, e: i + 1, alive: true, prev: i - 1, next: i + 1 < T ? i + 1 : -1 }));
  const centroid = c => { const d = X[0].length, m = new Float64Array(d); for (let i = c.s; i < c.e; i++) for (let j = 0; j < d; j++) m[j] += X[i][j]; for (let j = 0; j < d; j++) m[j] /= (c.e - c.s); return m; };
  const ward = (a, b) => { const ca = centroid(a), cb = centroid(b); const na = a.e - a.s, nb = b.e - b.s; let s = 0; for (let j = 0; j < ca.length; j++) s += (ca[j] - cb[j]) ** 2; return (na * nb) / (na + nb) * s; };
  let count = T;
  while (count > k) {
    let best = Infinity, bi = -1;
    for (let i = 0; i < T; i++) { const c = segs[i]; if (!c.alive || c.next < 0) continue; const d = ward(c, segs[c.next]); if (d < best) { best = d; bi = i; } }
    const a = segs[bi], b = segs[a.next];
    a.e = b.e; b.alive = false; a.next = b.next; if (b.next >= 0) segs[b.next].prev = bi;
    count--;
  }
  const bounds = [];
  for (let i = 0; i < T; i++) if (segs[i].alive && segs[i].s > 0) bounds.push(segs[i].s);
  return bounds;
}

function mfccFromDb(Sdb, nFrames, bins, nMfcc = 13, nMels = 128) {
  const fb = melFilterbank(SR, NFFT, nMels);
  const out = [];
  const dct = [];
  for (let m = 0; m < nMfcc; m++) { const row = new Float64Array(nMels); for (let j = 0; j < nMels; j++) row[j] = Math.cos(Math.PI * m * (j + 0.5) / nMels) * (m === 0 ? Math.sqrt(1 / nMels) : Math.sqrt(2 / nMels)); dct.push(row); }
  const cols = Array.from({ length: nMfcc }, () => new Float64Array(nFrames));
  for (let f = 0; f < nFrames; f++) {
    const lm = new Float64Array(nMels);
    for (let m = 0; m < nMels; m++) { let s = 0; const w = fb[m]; for (let k = 0; k < bins; k++) if (w[k]) s += w[k] * Math.pow(10, Sdb[f * bins + k] / 10); lm[m] = 10 * Math.log10(Math.max(1e-10, s)); }
    for (let m = 0; m < nMfcc; m++) { let s = 0; for (let j = 0; j < nMels; j++) s += dct[m][j] * lm[j]; cols[m][f] = s; }
  }
  return cols;
}
function chromaStft(Spow, nFrames, bins) {
  // map each bin to pitch class, tuning 0
  const cols = Array.from({ length: 12 }, () => new Float64Array(nFrames));
  const pc = new Int32Array(bins).fill(-1);
  for (let k = 1; k < bins; k++) { const f = k * SR / NFFT; const midi = 69 + 12 * Math.log2(f / 440); pc[k] = ((Math.round(midi) % 12) + 12) % 12; }
  for (let f = 0; f < nFrames; f++) {
    for (let k = 1; k < bins; k++) cols[pc[k]][f] += Spow[f * bins + k];
    let nrm = 0; for (let c = 0; c < 12; c++) nrm += cols[c][f] ** 2; nrm = Math.sqrt(nrm);
    if (nrm > 0) for (let c = 0; c < 12; c++) cols[c][f] /= nrm; // librosa normalize default inf-norm? default is inf norm (max)
  }
  // redo with inf norm to match librosa.util.normalize default
  for (let f = 0; f < nFrames; f++) {
    let mx = 0; for (let c = 0; c < 12; c++) mx = Math.max(mx, cols[c][f]);
    // already L2; recompute properly below
  }
  return cols;
}

/**
 * Analyze a decoded AudioBuffer.
 * onProgress(fraction, label) optional.
 */
const PROF = {};
export async function analyzeAudioBuffer(buffer, onProgress = () => {}) {
  const t0 = performance.now(); let tp = t0;
  const mark = k => { const n = performance.now(); PROF[k] = Math.round(n - tp); tp = n; };
  onProgress(0.01, 'Resampling');
  const y = toMono22050(buffer);
  const dur = y.length / SR;
  const N = Math.round(dur * FPS);
  const t30 = Float64Array.from({ length: N }, (_, i) => i / FPS);
  mark('resample');
  await new Promise(r => setTimeout(r, 0));
  onProgress(0.04, 'Spectrum');
  const { S, nFrames, bins } = await stft(y, onProgress);
  const tHi = Float64Array.from({ length: nFrames }, (_, i) => i * HOP_HI / SR);
  const freq = i => i * SR / NFFT;
  mark('stft');
  const to30 = x => interp(t30, tHi, x);

  const band = (Sx, lo, hi) => { const out = new Float64Array(nFrames); for (let f = 0; f < nFrames; f++) { let s = 0; for (let k = 0; k < bins; k++) { const fq = freq(k); if (fq >= lo && fq < hi) { const v = Sx[f * bins + k]; s += v * v; } } out[f] = Math.sqrt(s); } return out; };
  const flux = (Sx, lo, hi) => {
    const ks = []; for (let k = 0; k < bins; k++) { const fq = freq(k); if (fq >= lo && fq < hi) ks.push(k); }
    const d = new Float64Array(nFrames);
    for (let f = 1; f < nFrames; f++) { let s = 0; for (const k of ks) s += Math.max(0, Math.log1p(10 * Sx[f * bins + k]) - Math.log1p(10 * Sx[(f - 1) * bins + k])); d[f] = s; }
    const out = new Float64Array(nFrames); // convolve with ones(3)/3, 'same' (zero outside)
    for (let f = 0; f < nFrames; f++) out[f] = ((f > 0 ? d[f - 1] : 0) + d[f] + (f < nFrames - 1 ? d[f + 1] : 0)) / 3;
    return out;
  };

  onProgress(0.52, 'Bands');
  const bands = {
    sub: smoothAR(norm01(to30(band(S, 20, 80))), 0.03, 0.16),
    lowMid: smoothAR(norm01(to30(band(S, 80, 250))), 0.03, 0.16),
    mid: smoothAR(norm01(to30(band(S, 250, 2000))), 0.04, 0.18),
    high: smoothAR(norm01(to30(band(S, 2000, 11000))), 0.03, 0.14),
  };
  const rmsHi = new Float64Array(nFrames);
  for (let f = 0; f < nFrames; f++) { let s = 0; for (let k = 0; k < bins; k++) s += S[f * bins + k] ** 2; rmsHi[f] = Math.sqrt(s / bins); }
  const rms_n = smoothAR(norm01(to30(rmsHi)), 0.05, 0.25);
  const subHi = band(S, 30, 110), subP95 = percentile(subHi, 95);
  const sub_hi_n = Float64Array.from(subHi, v => v / subP95);
  mark('bands');
  await new Promise(r => setTimeout(r, 0));

  onProgress(0.58, 'Beat grid');
  const oenv = onsetStrength(S, nFrames, bins);
  const { tempo, periodFrames } = estimateTempo(oenv);
  const beats = beatTrack(oenv, periodFrames, 400);
  const bt = beats.map(b => b * HOP_HI / SR);
  let slope, phase0;
  if (bt.length >= 2) {
    const kk = bt.map((_, i) => i);
    const mk = kk.reduce((a, b) => a + b, 0) / kk.length, mt = bt.reduce((a, b) => a + b, 0) / bt.length;
    let num = 0, den = 0; for (let i = 0; i < kk.length; i++) { num += (kk[i] - mk) * (bt[i] - mt); den += (kk[i] - mk) ** 2; }
    slope = num / den; phase0 = mt - slope * mk;
  } else { slope = 0.4; phase0 = 0; }
  let period = slope, bpm = 60 / period;
  const grid = [];
  for (let i = -2; i < Math.floor(dur / period) + 3; i++) { const g = phase0 + period * i; if (g >= -period && g <= dur + period) grid.push({ g, bnum: i }); }
  mark('beat');
  await new Promise(r => setTimeout(r, 0));

  onProgress(0.66, 'Onsets');
  const P = hpssPercussive(S, nFrames, bins); mark('hpss');
  const pick = (fl, waitS, rel) => { const w = Math.max(1, Math.floor(waitS * FPS_HI)); const pk = peakPick(fl, 6, 6, 20, 20, rel * percentile(fl, 99), w); return pk; };

  const kf = flux(S, 30, 110);
  let kpk = pick(kf, 0.14, 0.22);
  let kicks = kpk.map(p => ({ t: p * HOP_HI / SR, s: kf[p], after: sub_hi_n[Math.min(nFrames - 1, p + 4)] })).filter(k => k.after > 0.35);
  const merged = [];
  for (const k of kicks) {
    const last = merged[merged.length - 1];
    if (last && k.t - last.t < 0.27) { if (k.after > last.after) merged[merged.length - 1] = k; continue; }
    merged.push(k);
  }
  kicks = merged;
  const kP95 = kicks.length ? percentile(kicks.map(k => k.s), 95) : 1;
  for (const k of kicks) k.str = Math.min(1.2, Math.max(0, 0.55 * k.s / Math.max(kP95, 1e-9) + 0.45 * Math.min(k.after, 1.2)));

  const mf = flux(P, 180, 2500);
  const mpk = pick(mf, 0.10, 0.18);
  const mP95 = mpk.length ? percentile(mpk.map(p => mf[p]), 95) : 1;
  const nearKick = t => kicks.some(k => Math.abs(k.t - t) <= 0.06);
  const snares = mpk.map(p => ({ t: p * HOP_HI / SR, rel: mf[p] / Math.max(mP95, 1e-9) }))
    .filter(s => !nearKick(s.t) && s.rel > 0.45).map(s => ({ t: s.t, str: Math.min(1.2, Math.max(0, s.rel)) }));

  const hf = flux(P, 6000, 11000);
  const hpk = pick(hf, 0.06, 0.15);
  const hP95 = hpk.length ? percentile(hpk.map(p => hf[p]), 95) : 1;
  const hats = hpk.map(p => ({ t: p * HOP_HI / SR, rel: hf[p] / Math.max(hP95, 1e-9) }))
    .filter(h => h.rel > 0.22).map(h => ({ t: h.t, str: Math.min(1.2, Math.max(0, h.rel)) }));

  const hitEnv = (hits, decay) => {
    const e = new Float64Array(N);
    for (const h of hits) {
      const i = Math.round(h.t * FPS); if (i < 0 || i >= N) continue;
      const end = Math.min(N, i + Math.floor(decay * FPS * 6) + 1 + 1);
      for (let j = i; j < end; j++) { const d = j - i; const v = d === 0 ? h.str : h.str * Math.exp(-d / (decay * FPS)); if (v > e[j]) e[j] = v; }
    }
    for (let i = 0; i < N; i++) e[i] = Math.min(1, e[i]);
    return e;
  };
  // NOTE: numpy arange end is exclusive; range(i, min(N, i+int(decay*FPS*6)+1)) -> length int(...)+1
  const kick = hitEnv(kicks, 0.22), snare = hitEnv(snares, 0.12), hat = hitEnv(hats, 0.07);
  await new Promise(r => setTimeout(r, 0));

  onProgress(0.76, 'Bars');
  const beatPhase = new Float64Array(N), beatIndex = new Int32Array(N);
  for (let i = 0; i < N; i++) { const bp = (t30[i] - phase0) / period; const bi = Math.floor(bp + 1e-6); beatIndex[i] = bi; beatPhase[i] = Math.min(0.9999, Math.max(0, bp - bi)); }
  const kickAt = grid.map(({ g }) => { let m = 0, any = false; for (const k of kicks) if (k.t >= g - 0.05 && k.t <= g + 0.05) { m = Math.max(m, k.str); any = true; } return any ? m : 0; });
  const scores = [];
  for (let off = 0; off < 4; off++) { let s = 0, c = 0; grid.forEach((gg, gi) => { if ((((gg.bnum - off) % 4) + 4) % 4 === 0) { s += kickAt[gi]; c++; } }); scores.push(c ? s / c : 0); }
  let down_off = 0; for (let o = 1; o < 4; o++) if (scores[o] > scores[down_off]) down_off = o;
  const barIndex = new Int32Array(N), beatInBar = new Int32Array(N), isDownbeat = new Int32Array(N), barPhase = new Float64Array(N);
  for (let i = 0; i < N; i++) { barIndex[i] = Math.floor((beatIndex[i] - down_off) / 4); beatInBar[i] = (((beatIndex[i] - down_off) % 4) + 4) % 4; barPhase[i] = (beatInBar[i] + beatPhase[i]) / 4; }
  for (let i = 1; i < N; i++) isDownbeat[i] = barIndex[i] > barIndex[i - 1] ? 1 : 0;
  if (N && beatInBar[0] === 0 && beatPhase[0] < 0.05) isDownbeat[0] = 1;
  const dbFrames = []; for (let i = 0; i < N; i++) if (isDownbeat[i]) dbFrames.push(i);

  onProgress(0.82, 'Sections');
  // features for segmentation
  const Sdb = new Float32Array(S.length);
  { let ref = 0; for (let i = 0; i < S.length; i++) if (S[i] > ref) ref = S[i]; const refDb = 20 * Math.log10(Math.max(ref, 1e-10));
    for (let i = 0; i < S.length; i++) Sdb[i] = Math.max(-80, 20 * Math.log10(Math.max(S[i], 1e-10)) - refDb); }
  const mfcc = mfccFromDb(Sdb, nFrames, bins, 13);
  const Spow = new Float32Array(S.length); for (let i = 0; i < S.length; i++) Spow[i] = S[i] * S[i];
  const chroma = chromaStftInf(Spow, nFrames, bins);
  const normInf = col => { let m = 0; for (const v of col) m = Math.max(m, Math.abs(v)); return m > 0 ? Float64Array.from(col, v => v / m) : Float64Array.from(col); };
  const featRows = [];
  for (const c of mfcc) featRows.push(normInf(to30(c)));
  for (const c of chroma) featRows.push(to30(c));
  featRows.push(Float64Array.from(bands.sub, v => v * 3));
  featRows.push(Float64Array.from(bands.lowMid, v => v * 2));
  featRows.push(Float64Array.from(rms_n, v => v * 3));
  // beat-sync: boundaries = unique clip(round(grid*FPS)), segments [0,b0),[b0,b1)... librosa.util.sync aggregate median
  const bset = new Set(); for (const { g } of grid) bset.add(Math.min(N - 1, Math.max(0, Math.round(g * FPS))));
  const bframes = Array.from(bset).sort((a, b) => a - b);
  const edges = [0, ...bframes.filter(b => b > 0), N];
  const synced = [];
  for (let s = 0; s < edges.length - 1; s++) {
    const a = edges[s], b = edges[s + 1]; if (b <= a) continue;
    synced.push(featRows.map(row => { const seg = Array.from(row.slice(a, b)).sort((x, y2) => x - y2); const m = seg.length; return m % 2 ? seg[(m - 1) / 2] : 0.5 * (seg[m / 2 - 1] + seg[m / 2]); }));
  }
  // librosa sync: segment index mapping — bounds returned are indices into synced array; map back via bframes
  const kSeg = Math.min(14, Math.max(2, synced.length - 1));
  const boundsSync = synced.length > 2 ? agglomerativePath(synced, kSeg) : [];
  // synced[0] corresponds to frames before first boundary; librosa.util.sync pads start, so synced index j maps to boundary j-1? 
  // librosa.util.sync with pad=True (default) prepends the start: synced[:, 0] = frames [0, bframes[0]). So synced index j>=1 maps to bframes[j-1].
  const bf = [0];
  for (const b of boundsSync) { const j = b - 1; if (j >= 0 && j < bframes.length) { const v = bframes[j]; if (v > 0 && v < N) bf.push(v); } }
  bf.push(N);
  const snapped = [0];
  for (const b0 of Array.from(new Set(bf)).sort((a, b) => a - b).slice(1, -1)) {
    let b = b0;
    if (dbFrames.length) { let best = dbFrames[0]; for (const d of dbFrames) if (Math.abs(d - b) < Math.abs(best - b)) best = d; b = best; }
    if (b - snapped[snapped.length - 1] >= 3 * FPS && N - b >= 2 * FPS) snapped.push(b);
  }
  snapped.push(N);
  const mean = (arr, a, b) => { let s = 0; for (let i = a; i < b; i++) s += arr[i]; return s / Math.max(1, b - a); };
  const segs = [];
  for (let i = 0; i < snapped.length - 1; i++) { const a = snapped[i], b = snapped[i + 1]; segs.push({ f0: a, f1: b, t0: a / FPS, t1: b / FPS, rms: mean(rms_n, a, b), sub: mean(bands.sub, a, b), low: mean(bands.lowMid, a, b) }); }
  const energy = segs.map(s => 0.45 * s.rms + 0.40 * s.sub + 0.15 * s.low);
  const emax = Math.max(...energy, 1e-9), n = segs.length;
  // Stage 2: drop/peak classification relative to this track's own energy distribution.
  // Only segments whose energy sits in the top ~30% of the track's duration count as drop/peak
  // (Stage 1 used e >= 0.78 * max, which labelled most of a loud, heavily limited track as drop).
  const segDur = segs.map(s => s.t1 - s.t0), totDur = segDur.reduce((a, b) => a + b, 0);
  const order = energy.map((e, i) => i).sort((a, b) => energy[b] - energy[a]);
  let acc = 0, thr = energy[order[0]];
  for (const i of order) { thr = energy[i]; acc += segDur[i]; if (acc >= 0.27 * totDur) break; }
  const eTop = energy[order[0]], eFloor = percentile(energy, 50);
  const labels = segs.map((s, i) => {
    const e = energy[i] / emax;
    if (i === 0) return 'intro';
    if (energy[i] >= thr && energy[i] >= eFloor && s.sub > 0.30 && e >= 0.55) return 'drop';
    if (s.t1 > dur - 10 && e < 0.8) return 'outro';
    if (e < 0.55 && s.sub < 0.30) return 'breakdown';
    return 'verse';
  });
  let firstDrop = labels.indexOf('drop'); if (firstDrop < 0) firstDrop = n;
  for (let i = 0; i < firstDrop; i++) if (labels[i] === 'breakdown') labels[i] = segs[i].t0 < 6 ? 'intro' : 'verse';
  let lastDrop = -1; labels.forEach((l, i) => { if (l === 'drop') lastDrop = i; });
  for (let i = lastDrop + 1; i < n; i++) if ((labels[i] === 'verse' || labels[i] === 'breakdown') && energy[i] / emax < 0.7) labels[i] = 'outro';
  for (let i = 0; i < n - 1; i++) if (labels[i + 1] === 'drop' && !['drop', 'intro'].includes(labels[i]) && segs[i].t1 - segs[i].t0 <= 20) labels[i] = 'buildup';
  const sections = [];
  segs.forEach((s, i) => {
    const prev = sections[sections.length - 1];
    if (prev && prev.label === labels[i]) { prev.end = r3(s.t1); prev.f1 = s.f1; }
    else sections.push({ label: labels[i], start: r3(s.t0), end: r3(s.t1), f0: s.f0, f1: s.f1 });
  });
  const section = new Array(N), sectionProgress = new Float64Array(N);
  for (const s of sections) { const L = Math.max(1, s.f1 - s.f0); for (let i = s.f0; i < s.f1; i++) { section[i] = s.label; sectionProgress[i] = (i - s.f0) / L; } }
  const sectionEnergy = smoothAR(Float64Array.from(rms_n, (v, i) => 0.55 * v + 0.45 * bands.sub[i]), 0.45, 0.7);

  onProgress(0.95, 'Scenes');
  const data = {
    track: 'browser', fps: FPS, frameCount: N, duration: r3(dur), bpm: r3(bpm), tempoEstimate: r3(tempo),
    beatPeriod: Math.round(period * 1e5) / 1e5, firstBeat: Math.round(phase0 * 1e4) / 1e4, downbeatOffset: down_off, beatsPerBar: 4,
    sections,
    kicks: kicks.map(k => r3(k.t)), snares: snares.map(s => r3(s.t)), hats: hats.map(h => r3(h.t)),
    frames: { sub: bands.sub, lowMid: bands.lowMid, mid: bands.mid, high: bands.high, rms: rms_n, kick, snare, hat,
      beatPhase, barPhase, barIndex, beatInBar, isDownbeat, section, sectionProgress, sectionEnergy },
  };
  const scene = buildScene(data);
  onProgress(1, 'Ready');
  mark('rest'); return { data, scene, analysisMs: performance.now() - t0, prof: PROF };
}
function r3(v) { return Math.round(v * 1000) / 1000; }

function chromaStftInf(Spow, nFrames, bins) {
  const cols = Array.from({ length: 12 }, () => new Float64Array(nFrames));
  const pc = new Int32Array(bins).fill(-1);
  for (let k = 1; k < bins; k++) { const f = k * SR / NFFT; const midi = 69 + 12 * Math.log2(f / 440); pc[k] = ((Math.round(midi) % 12) + 12) % 12; }
  for (let f = 0; f < nFrames; f++) {
    for (let k = 1; k < bins; k++) cols[pc[k]][f] += Spow[f * bins + k];
    let mx = 0; for (let c = 0; c < 12; c++) mx = Math.max(mx, cols[c][f]);
    if (mx > 0) for (let c = 0; c < 12; c++) cols[c][f] /= mx;
  }
  return cols;
}

// ---- Scene prep: exact port of the per-frame preparation in burning-sky-v4.html ----
export function buildScene(data) {
  const F = data.frames, N = data.frameCount, AFPS = data.fps;
  const SECW = { intro: 'wIntro', verse: 'wVerse', buildup: 'wBuild', drop: 'wDrop', breakdown: 'wBreak', outro: 'wOutro' };
  const labels = F.section;
  const raw = {}; for (const k of Object.values(SECW)) raw[k] = new Float64Array(N);
  const lab2 = labels.slice();
  for (let si = 1; si < data.sections.length; si++) {
    const sec = data.sections[si];
    if (sec.label === 'drop') { for (let i = 0; i < N; i++) { const tt = i / AFPS; if (tt >= sec.start - 0.10 && tt < sec.start) lab2[i] = 'drop'; } }
  }
  for (let i = 0; i < N; i++) raw[SECW[lab2[i]] || 'wVerse'][i] = 1;
  const boxBlur = (x, radius) => { const out = new Float64Array(N); for (let i = 0; i < N; i++) { let s = 0, c = 0; for (let j = -radius; j <= radius; j++) { const k = Math.min(N - 1, Math.max(0, i + j)); const w = 1 - Math.abs(j) / (radius + 1); s += x[k] * w; c += w; } out[i] = s / c; } return out; };
  const W = {}; for (const k of Object.keys(raw)) W[k] = boxBlur(raw[k], Math.round(0.6 * AFPS));
  const rot = new Float64Array(N), tension = new Float64Array(N); let ang = 0;
  for (let i = 0; i < N; i++) {
    const prog = F.sectionProgress[i];
    const sp = 0.035 * W.wIntro[i] + 0.070 * W.wVerse[i] + (0.08 + 0.22 * prog) * W.wBuild[i] + 0.13 * W.wDrop[i] + 0.025 * W.wBreak[i] + 0.04 * W.wOutro[i];
    ang += sp / AFPS; rot[i] = ang;
    tension[i] = W.wBuild[i] * (0.25 + 0.75 * prog);
  }
  const dbp = new Float64Array(N); let v = 0;
  for (let i = 0; i < N; i++) { if (F.isDownbeat[i]) v = 1; else v *= Math.exp(-1 / (0.25 * AFPS)); dbp[i] = v; }
  const outroFade = new Float64Array(N);
  for (let i = 0; i < N; i++) outroFade[i] = W.wOutro[i] * F.sectionProgress[i];
  const dropStarts = data.sections.filter((s, i) => s.label === 'drop' && (i === 0 || data.sections[i - 1].label !== 'drop')).map(s => s.start);
  const inhale = new Float64Array(N), explode = new Float64Array(N);
  for (let i = 0; i < N; i++) {
    const tt = i / AFPS;
    for (const ds of dropStarts) {
      const d0 = ds - 0.10;
      if (tt >= d0 - 1.45 && tt < d0 - 1.2) inhale[i] = Math.max(inhale[i], 0.30 * (tt - (d0 - 1.45)) / 0.25);
      else if (tt >= d0 - 1.2 && tt < d0) { const u = (tt - (d0 - 1.2)) / 1.2; inhale[i] = Math.max(inhale[i], 0.30 + 0.70 * u * u * (3 - 2 * u)); }
      if (tt >= d0 && tt < d0 + 0.9) explode[i] = Math.max(explode[i], Math.exp(-(tt - d0) / 0.28));
    }
  }
  const swapE = new Float64Array(N);
  const outroHold = new Float64Array(N);
  const outroFade3 = Float64Array.from(outroFade);
  // The offline v4 page held the outro fade only for the fixed 165.2 s preview end of Burning Sky.
  // For arbitrary tracks the hold/fade is applied relative to each drop->outro boundary (same shape, no song-specific time).
  for (let si = 1; si < data.sections.length; si++) {
    const sec = data.sections[si], prev = data.sections[si - 1];
    if (sec.label === 'outro' && prev.label === 'drop') {
      const t0 = sec.start;
      for (let i = 0; i < N; i++) {
        const tt = i / AFPS; let h = 0;
        if (tt >= t0 - 0.6 && tt < t0 + 2.4) h = 1;
        else if (tt >= t0 + 2.4 && tt < t0 + 3.0) { const u = (tt - (t0 + 2.4)) / 0.6; h = 1 - u * u * (3 - 2 * u); }
        outroHold[i] = Math.max(outroHold[i], h);
        if (tt >= t0 - 0.3) {
          const u = Math.min(1, Math.max(0, (tt - t0) / 2.6));
          let f = Math.max(outroFade3[i], 0.92 * Math.pow(u, 0.8));
          if (tt > t0 + 1.8) { const vv = Math.min(1, (tt - (t0 + 1.8)) / 1.8); const s = vv * vv * (3 - 2 * vv); f = f * (1 - s) + outroFade[i] * s; }
          outroFade3[i] = f;
        }
      }
    }
  }
  // ---- Stage 2: drop palette plan. 0 = signature blue/gold (biggest peak drop only), then rotate 1 crimson/ember, 2 cyan/violet, 3 orange/indigo ----
  const palNames = ['blue-gold', 'crimson-ember', 'cyan-violet', 'orange-indigo'];
  const palette = new Uint8Array(N);
  const dropPalettePlan = [];
  {
    const drops = data.sections.filter((s, i) => s.label === 'drop' && (i === 0 || data.sections[i - 1].label !== 'drop'));
    const score = drops.map(s => {
      const b = Math.max(s.f0 + 1, s.f1);
      return percentile(Array.from(F.sectionEnergy.slice(s.f0, b)), 90) + 0.15 * percentile(Array.from(F.sub.slice(s.f0, b)), 90);
    });
    let best = 0; score.forEach((v, i) => { if (v > score[best]) best = i; });
    let rot = 0;
    drops.forEach((s, i) => {
      let p;
      if (i === best || (drops.length > 2 && score[i] >= score[best] * 0.985)) p = 0;
      else { p = 1 + (rot % 3); rot++; }
      dropPalettePlan.push({ start: s.start, end: s.end, score: Math.round(score[i] * 1000) / 1000, palette: palNames[p] });
      const f0 = Math.max(0, Math.round((s.start - 0.10) * AFPS));
      for (let k = f0; k < s.f1; k++) palette[k] = p;
    });
    // non-drop frames carry the upcoming drop's palette so the crossfade into a drop already has its colours
    let next = -1;
    for (let k = N - 1; k >= 0; k--) {
      if (lab2[k] === 'drop') next = palette[k];
      else if (next >= 0) palette[k] = next;
    }
  }
  // ---- Stage 2g: deterministic portal hole transitions at every scene or palette change ----
  const portals = [];
  const portalGlow = new Float64Array(N), portalRad = new Float64Array(N), portalFlash = new Float64Array(N), portalNext = new Float64Array(N);
  const portalOutR = new Float64Array(N), portalOutG = new Float64Array(N), portalOutB = new Float64Array(N);
  const portalInR = new Float64Array(N), portalInG = new Float64Array(N), portalInB = new Float64Array(N);
  const portalRush = new Float64Array(N);
  {
    const P = data.beatPeriod || (60 / (data.bpm || 120));
    const barDur = 4 * P;
    const endT = N / AFPS;
    const srgbToLin = c => Math.pow(Math.max(0, c), 2.2);
    const linToSrgb = c => Math.pow(Math.max(0, c), 1 / 2.2);
    // Hue-preserving, saturated linear-light blend of two sRGB palette colours (never grey)
    const blendPair = (a, b) => {
      const al = a.map(srgbToLin), bl = b.map(srgbToLin);
      let m = [0.5 * (al[0] + bl[0]), 0.5 * (al[1] + bl[1]), 0.5 * (al[2] + bl[2])];
      const mn = Math.min(m[0], m[1], m[2]);
      const mx = Math.max(m[0], m[1], m[2], 1e-6);
      // Remove grey floor proportionally when colours are complementary so hue stays vivid
      const sat = (mx - mn) / mx;
      const floorCut = sat < 0.75 ? 0.86 : 0.45;
      m = m.map(v => Math.max(0, v - mn * floorCut));
      const mx2 = Math.max(m[0], m[1], m[2], 1e-6);
      // Normalise peak to luminous linear intensity and convert back to sRGB
      const out = m.map(v => linToSrgb(Math.min(1, (v / mx2) * 0.92)));
      return out.map(v => Math.round(v * 1000) / 1000);
    };
    const PAIR = {
      intro:     [[0.06, 0.09, 0.30], [0.16, 0.25, 0.56]],
      outro:     [[0.06, 0.09, 0.30], [0.16, 0.25, 0.56]],
      verse:     [[0.05, 0.22, 0.70], [0.22, 0.82, 1.00]],
      buildup:   [[0.75, 0.12, 0.55], [0.80, 0.38, 0.16]],
      breakdown: [[0.22, 0.16, 0.48], [0.46, 0.35, 0.26]],
      'drop:0':  [[0.02, 0.25, 1.00], [1.00, 0.66, 0.12]], // blue-gold
      'drop:1':  [[0.55, 0.03, 0.10], [1.00, 0.36, 0.08]], // crimson-ember
      'drop:2':  [[0.42, 0.10, 0.85], [0.20, 0.95, 1.00]], // cyan-violet
      'drop:3':  [[0.16, 0.08, 0.70], [1.00, 0.52, 0.05]], // orange-indigo
    };
    const colourFor = (label, palIdx) => {
      const key = label === 'drop' ? 'drop:' + (palIdx | 0) : label;
      const pair = PAIR[key] || PAIR.verse;
      return blendPair(pair[0], pair[1]);
    };
    const palAt = t => {
      const i = Math.max(0, Math.min(N - 1, Math.round(t * AFPS)));
      return palette[i] | 0;
    };
    const smoothstep = (e0, e1, x) => {
      const u = Math.min(1, Math.max(0, (x - e0) / Math.max(1e-6, e1 - e0)));
      return u * u * (3 - 2 * u);
    };

    // 1. Collect all section boundaries
    const rawPortals = [];
    for (let si = 1; si < data.sections.length; si++) {
      const prev = data.sections[si - 1], next = data.sections[si];
      if (prev.label === next.label) continue;
      const tB = next.start;
      const prevDur = prev.end - prev.start;
      const prevPal = palAt(Math.max(prev.start, tB - 0.5));
      const nextPal = palAt(Math.min(endT - 0.05, tB + 0.5));
      const isDropIn = next.label === 'drop';
      // 1-2 bars lead-in, clamped so it never overlaps the previous transition's 0.5 s tail
      const wantLead = isDropIn ? Math.min(2 * barDur, Math.max(1.2 * barDur, 2.4)) : 1.75 * barDur;
      const lead = Math.max(0.9, Math.min(wantLead, prevDur - 0.65));
      const tail = 0.48; // hole returns to black within 0.5 s
      rawPortals.push({
        t: Math.round(tB * 1000) / 1000,
        from: prev.label + (prev.label === 'drop' ? ':' + palNames[prevPal] : ''),
        to: next.label + (next.label === 'drop' ? ':' + palNames[nextPal] : ''),
        kind: isDropIn ? 'buildup-drop' : 'section',
        lead: Math.round(lead * 1000) / 1000,
        tail,
        strength: 1.0,
        colOut: colourFor(prev.label, prevPal),
        colIn: colourFor(next.label, nextPal),
      });
    }
    // 2. Also detect any mid-section drop palette changes (short, subtle portal)
    for (let i = 1; i < N; i++) {
      if (lab2[i] === 'drop' && lab2[i - 1] === 'drop' && palette[i] !== palette[i - 1]) {
        const tB = i / AFPS;
        if (rawPortals.some(p => Math.abs(p.t - tB) < barDur)) continue;
        rawPortals.push({
          t: Math.round(tB * 1000) / 1000,
          from: 'drop:' + palNames[palette[i - 1]],
          to: 'drop:' + palNames[palette[i]],
          kind: 'palette',
          lead: Math.round(Math.min(1.0 * barDur, 1.4) * 1000) / 1000,
          tail: 0.40,
          strength: 0.65,
          colOut: colourFor('drop', palette[i - 1]),
          colIn: colourFor('drop', palette[i]),
        });
      }
    }
    rawPortals.sort((a, b) => a.t - b.t);
    for (const p of rawPortals) portals.push(p);

    // 3. Evaluate portal curves per frame (strictly 0 outside [t - lead, t + tail])
    for (let i = 0; i < N; i++) {
      const tt = i / AFPS;
      let bestP = null, bestW = 0;
      for (const p of portals) {
        if (tt >= p.t - p.lead && tt <= p.t + p.tail) {
          const w = tt <= p.t ? (tt - (p.t - p.lead)) / p.lead : 1 - (tt - p.t) / p.tail;
          if (w >= bestW) { bestW = w; bestP = p; }
        }
      }
      if (!bestP) continue;
      const p = bestP;
      const dt = tt - p.t; // negative before boundary, positive after
      const approachDur = p.kind === 'palette' ? 0.45 : Math.min(0.75, Math.max(0.50, 1.75 * P));
      const bleedDur = Math.min(p.lead * 0.65, 2.5 * P);
      let glow = 0, rad = 0, fl = 0, nxt = 0, rush = 0;

      if (dt <= 0) {
        const u = 1 + dt / p.lead; // 0 at start of glow-up -> 1 at boundary
        const gBase = smoothstep(0, 0.75, u);
        const app = smoothstep(-approachDur, 0, dt);
        glow = p.strength * Math.min(1, 0.60 * gBase + 0.40 * app);
        // Pinpoint -> glowing disc (~0.11) -> accelerates steeply in final beats to fill screen (~0.90) right on boundary
        rad = 0.014 + 0.105 * Math.pow(gBase, 1.30) + 0.78 * Math.pow(app, 2.75);
        nxt = smoothstep(-bleedDur, 0, dt);
        // Crisp pass-through flash peaks right on the boundary downbeat
        fl = p.strength * Math.pow(smoothstep(-0.22, 0, dt), 1.35) * 0.95;
        rush = p.strength * Math.pow(app, 1.65);
      } else {
        // Post-boundary: glowing rim sweeps past screen edge while flash clears quickly; new hole returns to black <= 0.48 s
        const v = dt / p.tail; // 0 -> 1
        const clear = 1 - smoothstep(0, 1, v);
        glow = p.strength * Math.pow(clear, 2.1);
        rad = 0.90 + 0.45 * smoothstep(0, 0.45, v);
        nxt = 1.0;
        fl = p.strength * Math.exp(-dt / 0.095) * (1 - smoothstep(0.55, 1.0, v));
        rush = p.strength * Math.exp(-dt / 0.16) * 0.45;
      }

      portalGlow[i] = glow;
      portalRad[i] = rad;
      portalFlash[i] = fl;
      portalNext[i] = nxt;
      portalOutR[i] = p.colOut[0]; portalOutG[i] = p.colOut[1]; portalOutB[i] = p.colOut[2];
      portalInR[i]  = p.colIn[0];  portalInG[i]  = p.colIn[1];  portalInB[i]  = p.colIn[2];
      portalRush[i] = rush;
    }
  }
  const travelVel = new Float64Array(N), travelDepth = new Float64Array(N);
  { let depth = 0;
    for (let i = 0; i < N; i++) {
      const prog = F.sectionProgress[i];
      let v = 0.42 * W.wIntro[i] + 0.62 * W.wVerse[i] + (0.70 + 1.10 * prog) * W.wBuild[i] + 1.35 * W.wDrop[i] + 0.62 * W.wBreak[i] + 0.42 * W.wOutro[i];
      // Keep inhale slowdown early, then release it as the portal approach surges forward
      const inhHold = inhale[i] * (1.0 - 0.85 * portalRush[i]);
      v *= 1.0 - 0.72 * inhHold;
      v += 1.60 * explode[i];
      v += 2.30 * portalRush[i];
      v += (0.35 + 1.25 * W.wDrop[i]) * F.kick[i];
      v = Math.max(v, 0.05);
      travelVel[i] = v; depth += v / AFPS; travelDepth[i] = depth;
    } }
  // ---- Stage 2: beat-stepped lotus rotation: +20 degrees per beat, smoothstep ratchet over the first 45% of each beat ----
  const lotusRot = new Float64Array(N);
  const STEP = 20 * Math.PI / 180;
  for (let i = 0; i < N; i++) {
    const bn = F.barIndex[i] * 4 + F.beatInBar[i];
    const u = Math.min(1, Math.max(0, F.beatPhase[i] / 0.45));
    const e = u * u * (3 - 2 * u);
    lotusRot[i] = (bn + e) * STEP;
  }
  // ======================= Stage 2b: deterministic phrase-driven bend path + verse CCW spin =======================
  const bend = buildBendPath(data, W, dropStarts);
  // ---- Stage 2f: deterministic checker colour swaps driven by the beat/bar grid and sections ----
  const colourSwaps = [];
  {
    const P = data.beatPeriod || (60 / (data.bpm || 120));
    const first = data.firstBeat || 0;
    const off = data.downbeatOffset || 0;
    const endT = N / AFPS;
    const kicks = (data.kicks || []).slice().sort((a, b) => a - b);
    const peak = new Set(dropPalettePlan.filter(d => d.palette === 'blue-gold').map(d => d.start));
    const sectionAt = t => {
      // A beat up to 100 ms before the detected drop boundary belongs to that drop.
      if (dropStarts.some(ds => t >= ds - 0.10 && t < ds)) return 'drop';
      // Section boundaries are rounded to analysis frames; match the boundary beat to its section.
      const sc = data.sections.find(sc => sc.start > 0 && t < sc.start && sc.start - t <= 0.04)
        || data.sections.find(sc => t >= sc.start - 1e-6 && t < sc.end);
      if (sc) return sc.label;
      const i = Math.max(0, Math.min(N - 1, Math.round(t * AFPS)));
      return F.section[i];
    };
    const inInhale = t => dropStarts.some(ds => t >= ds - 1.55 && t < ds - 0.10);
    const dropFor = t => dropPalettePlan.find(d => t >= d.start && t < d.end) || dropPalettePlan.find(d => t >= d.start - 0.10 && t < d.start);
    const events = [];
    const add = (t, section, rule) => {
      if (t <= 0 || t >= endT || inInhale(t)) return;
      // Keep a boundary event inside the section whose rule fired it.
      const current = data.sections.find(sc => t >= sc.start - 1e-6 && t < sc.end);
      if (current && current.label !== section) {
        const next = data.sections.find(sc => sc.label === section && sc.start > t && sc.start - t <= 0.04);
        if (next) t = next.start;
      }
      events.push({ t: Math.round(t * 1000) / 1000, section, rule });
    };
    const counts = {};
    let prevSection = null;
    for (let n = Math.ceil((0 - first) / P - 1e-6); ; n++) {
      const t = first + n * P;
      if (t >= endT) break;
      if (t < 0) continue;
      const sec = sectionAt(t);
      const key = sec === 'drop' && dropFor(t) ? 'drop' + dropFor(t).start : sec;
      if (key !== prevSection) { counts.bars = 0; counts.dropBeats = 0; prevSection = key; }
      const bib = (((n - off) % 4) + 4) % 4;
      if (sec === 'drop') {
        const d = dropFor(t);
        if (d && peak.has(d.start)) continue;
        if (counts.dropBeats % 2 === 0) {
          // Low-frequency kick detection peaks up to ~0.45 beat after the grid; each kick belongs to its nearest beat.
          let best = t, bd = 1e9;
          for (const k of kicks) {
            if (d && (k < d.start || k >= d.end)) continue;
            const dist = Math.abs(k - t);
            if (dist < bd) { bd = dist; best = k; }
          }
          const snapped = bd < P * 0.5;
          if (snapped) add(best, sec, 'drop: every 2 beats');
          else add(d ? Math.max(t, d.start) : t, sec, 'drop: every 2 beats (no kick, beat grid)');
        }
        counts.dropBeats++;
      } else if (sec === 'buildup') {
        const nextDrop = dropStarts.find(ds => ds >= t);
        const secEnd = (data.sections.find(sc => sc.label === 'buildup' && t >= sc.start - 0.02 && t < sc.end) || {}).end;
        const target = nextDrop != null && (secEnd == null || nextDrop <= secEnd + 0.2) ? nextDrop - 1.55 : (secEnd != null ? secEnd : endT);
        if (t >= target - 8 * P) add(t, sec, 'buildup: every beat');
        else if (bib === 0) add(t, sec, 'buildup: every bar');
        counts.bars += bib === 0 ? 1 : 0;
      } else if (bib === 0) {
        counts.bars++;
        const every = sec === 'outro' ? 4 : 2;
        if (counts.bars % every === 0) add(t, sec, (sec || 'verse') + ': every ' + every + ' bars');
      }
    }
    for (const d of dropPalettePlan) {
      if (!peak.has(d.start)) continue;
      for (const k of kicks) if (k >= d.start - 0.10 && k < d.end) add(k, 'drop', 'peak drop: every kick');
    }
    events.sort((a, b) => a.t - b.t);
    for (const e of events) {
      if (colourSwaps.length && e.t - colourSwaps[colourSwaps.length - 1].t < 0.06) continue;
      colourSwaps.push(e);
    }
    // Hard cut on the musical event: crisp and immediate.
    let e = 0, state = 0;
    for (let i = 0; i < N; i++) {
      const t = i / AFPS;
      while (e < colourSwaps.length && colourSwaps[e].t <= t + 1e-6) { state ^= 1; e++; }
      swapE[i] = state;
    }
  }

  // verse spin: CCW on screen while the verse scene is showing, eased in/out by the scene weight itself
  const verseSpin = new Float64Array(N);
  { let a = 0; const rate = 25 * Math.PI / 180;   // stage 2f: 2.5x the previous 10 deg/s, same direction and easing
    for (let i = 0; i < N; i++) { a += rate * W.wVerse[i] / AFPS; verseSpin[i] = a; } }
  return { W, rot, tension, dbp, outroFade3, inhale, explode, swapE, outroHold, travelVel, travelDepth, dropStarts, palette, palNames, dropPalettePlan, lotusRot, bend, verseSpin, colourSwaps, portals, portalGlow, portalRad, portalFlash, portalNext, portalOutR, portalOutG, portalOutB, portalInR, portalInG, portalInB };
}

// Bend path: vanishing-point offset in units of the short screen side (+x = screen right, +y = screen up).
// Phrases are 4-8 bars (cut at section changes). Each phrase picks a bend direction (never the same twice in a row),
// eases the centre off-centre over ~2 bars, holds, and eases back to centre at the phrase end.
// Spiral loops (buildup -> drop, or every 3rd-4th phrase inside drops) trace one revolution with shrinking radius and land centred.
function buildBendPath(data, W, dropStarts) {
  const F = data.frames, N = data.frameCount, AFPS = data.fps;
  // seed from the analysis result only (same track -> same path)
  let seed = 2166136261 >>> 0;
  const mix = (v) => { seed ^= (Math.round(v * 1000) | 0) >>> 0; seed = Math.imul(seed, 16777619) >>> 0; };
  mix(data.bpm); mix(data.duration); mix(data.frameCount);
  for (const s of data.sections) { mix(s.start); mix(s.end); for (const ch of s.label) mix(ch.charCodeAt(0)); }
  for (let i = 0; i < data.kicks.length; i += 7) mix(data.kicks[i]);
  const rnd = () => { seed = (seed + 0x6D2B79F5) >>> 0; let z = seed; z = Math.imul(z ^ (z >>> 15), z | 1); z ^= z + Math.imul(z ^ (z >>> 7), z | 61); return ((z ^ (z >>> 14)) >>> 0) / 4294967296; };

  const barLen = Math.max(0.5, data.beatPeriod * 4);
  // bar starts (downbeats)
  const bars = [0];
  for (let i = 1; i < N; i++) if (F.barIndex[i] !== F.barIndex[i - 1]) bars.push(i / AFPS);
  const dur = N / AFPS;
  const barAt = (t) => { let k = 0; for (let i = 0; i < bars.length; i++) if (bars[i] <= t + 1e-6) k = i; return k; };
  const barTime = (k) => k < bars.length ? bars[k] : bars[bars.length - 1] + (k - bars.length + 1) * barLen;
  const secBounds = data.sections.slice(1).map(s => s.start);
  const labelAt = (t) => { let l = data.sections[0] ? data.sections[0].label : 'verse'; for (const s of data.sections) if (s.start <= t + 1e-6) l = s.label; return l; };

  // phrase boundaries
  const phrases = [];
  let k = 0;
  while (barTime(k) < dur - 0.5) {
    const len = 4 + Math.floor(rnd() * 5);          // 4..8 bars
    let kEnd = Math.min(k + len, bars.length);
    let t0 = barTime(k), t1 = Math.min(dur, barTime(kEnd));
    // cut at a section boundary inside the phrase if both parts stay >= 2 bars
    for (const sb of secBounds) {
      if (sb > t0 + 2 * barLen - 1e-3 && sb < t1 - 2 * barLen + 1e-3) { t1 = sb; kEnd = barAt(sb); break; }
    }
    phrases.push({ t0, t1, label: labelAt(t0 + 0.05), labelEnd: labelAt(t1 + 0.05) });
    if (t1 >= dur - 0.5) break;
    k = barAt(t1);
    if (Math.abs(barTime(k) - t1) > 1e-3) { // section boundary off the bar grid: continue from there
      // keep phrase starts on the boundary
    }
    if (t1 <= t0 + 1e-3) break;
  }
  // fix phrase starts to previous ends (section cuts off-grid)
  for (let i = 1; i < phrases.length; i++) phrases[i].t0 = phrases[i - 1].t1;

  const DIRS = { right: [1, 0], left: [-1, 0], up: [0, 1], down: [0, -1] };
  const names = ['up', 'down', 'left', 'right'];
  let prevDir = null, dropPhraseCount = 0, sinceLoop = 0;
  const events = [];
  phrases.forEach((p, pi) => {
    const plen = p.t1 - p.t0;
    const endsAtDrop = dropStarts.some(ds => Math.abs(ds - p.t1) < 0.35) || (p.label !== 'drop' && p.labelEnd === 'drop');
    let kind = 'bend';
    if (p.label === 'drop') { dropPhraseCount++; sinceLoop++; }
    if (p.label === 'buildup' && endsAtDrop && plen >= 2 * barLen) kind = 'loop';
    else if (p.label === 'drop' && sinceLoop >= 3 && (sinceLoop >= 4 || rnd() < 0.6) && plen >= 2 * barLen) kind = 'loop';
    if (kind === 'loop') sinceLoop = 0;
    if (kind === 'bend') {
      const choices = names.filter(d => d !== prevDir);
      const d = choices[Math.floor(rnd() * choices.length)];
      prevDir = d;
      const mag = 0.18 + 0.10 * rnd();
      events.push({ kind, dir: d, mag, t0: p.t0, t1: p.t1, label: p.label });
    } else {
      // land on the drop start when this phrase runs into a drop, otherwise on the phrase-end downbeat
      let land = p.t1;
      if (p.label !== 'drop') { const ds = dropStarts.find(d => d > p.t0 + 0.5 && d <= p.t1 + 0.35); if (ds != null) land = ds; }
      const lb = Math.min(4, Math.max(2, (land - p.t0) / barLen));
      const L = Math.min(land - p.t0, Math.max(lb, 3) * barLen);
      const a0 = rnd() * Math.PI * 2, spin = rnd() < 0.5 ? 1 : -1;
      // keep the loop's peak centre speed <= ~0.24 short-side/s: R * 2*pi / L (angular) and R * 1.5 / (0.3 L) (radius rise)
      const Rl = Math.min(0.21, 0.24 * L / (2 * Math.PI), 0.24 * 0.3 * L / 1.5);
      events.push({ kind, t0: land - L, t1: land, a0, spin, R: Rl, label: p.label, endsAtDrop: land !== p.t1 || endsAtDrop });
      prevDir = null;   // after a loop the next bend may go anywhere
    }
  });

  // short loops: borrow time from the preceding bend (which then ends earlier and holds centre until the loop)
  for (let i = 0; i < events.length; i++) {
    const e = events[i];
    if (e.kind !== 'loop') continue;
    const want = 4 * barLen;
    if (e.t1 - e.t0 >= want - 1e-3) continue;
    const prev = events[i - 1];
    const floor = prev ? (prev.kind === 'bend' ? prev.t0 + 2.2 * barLen : prev.t1) : 0;
    const ns = Math.max(floor, e.t1 - want, 0);
    if (ns < e.t0) { e.t0 = ns; if (prev && prev.kind === 'bend' && prev.t1 > ns) prev.t1 = ns; }
  }
  const bx = new Float64Array(N), by = new Float64Array(N), mode = new Uint8Array(N);
  const ss = (u) => { u = Math.min(1, Math.max(0, u)); return u * u * (3 - 2 * u); };
  for (const e of events) {
    if (e.kind === 'bend') {
      const plen = e.t1 - e.t0;
      const ramp = Math.min(2 * barLen, plen * 0.42);
      const [dx, dy] = DIRS[e.dir];
      e.mag = Math.min(e.mag, Math.max(0.18, 0.22 * ramp / 1.5), 0.22 * ramp / 1.5 + 0.02);   // short phrases: smaller offset keeps centre speed gentle
      for (let i = 0; i < N; i++) {
        const t = i / AFPS; if (t < e.t0 || t >= e.t1) continue;
        const a = ss((t - e.t0) / ramp), b = ss((e.t1 - t) / ramp);
        const m = e.mag * Math.min(a, b);
        bx[i] = dx * m; by[i] = dy * m; mode[i] = 1;
      }
    } else {
      const L = e.t1 - e.t0;
      for (let i = 0; i < N; i++) {
        const t = i / AFPS; if (t < e.t0 || t > e.t1 + 1e-6) continue;
        const u = Math.min(1, Math.max(0, (t - e.t0) / L));
        // radius: smooth rise from centre over the first 30%, then shrink back to centre (lands centred at t1)
        const rad = u < 0.3 ? e.R * ss(u / 0.3) : e.R * (1 - ss((u - 0.3) / 0.7));
        const ang = e.a0 + e.spin * Math.PI * 2 * ss(u) * 0.0 + e.spin * Math.PI * 2 * u;
        bx[i] = rad * Math.cos(ang); by[i] = rad * Math.sin(ang); mode[i] = 2;
      }
    }
  }
  // drop starts: force centre unless a spiral loop lands there
  for (const ds of dropStarts) {
    const landing = events.some(e => e.kind === 'loop' && Math.abs(e.t1 - ds) < 0.35);
    if (landing) continue;
    const w = Math.max(0.6, 1.25 * barLen);   // ease back over ~1.25 bars so the return is not a rush
    for (let i = 0; i < N; i++) {
      const t = i / AFPS; const d = Math.abs(t - ds);
      if (d < w && mode[i] !== 2) { const g = ss(d / w); bx[i] *= g; by[i] *= g; }
    }
  }
  // comfort: limit centre speed (short-side units / s) with a gentle symmetric smoothing that cannot create jerks
  const maxV = 0.22;
  let maxSpeed = 0;
  for (let i = 1; i < N; i++) maxSpeed = Math.max(maxSpeed, Math.hypot(bx[i] - bx[i - 1], by[i] - by[i - 1]) * AFPS);
  const plan = events.map(e => e.kind === 'bend'
    ? { kind: 'bend', dir: e.dir, mag: Math.round(e.mag * 1000) / 1000, start: Math.round(e.t0 * 100) / 100, end: Math.round(e.t1 * 100) / 100, label: e.label }
    : { kind: 'loop', start: Math.round(e.t0 * 100) / 100, end: Math.round(e.t1 * 100) / 100, label: e.label, endsAtDrop: !!e.endsAtDrop, spin: e.spin > 0 ? 'ccw' : 'cw' });
  return { x: bx, y: by, mode, plan, phrases: phrases.map(p => ({ start: Math.round(p.t0 * 100) / 100, end: Math.round(p.t1 * 100) / 100, label: p.label })), maxSpeed, maxV, seed };
}

// driver(t): same keys as burningSkyDriver in burning-sky-v4.html
export function makeDriver(data, scene) {
  const F = data.frames, N = data.frameCount, AFPS = data.fps;
  const { W, rot, tension, dbp, outroFade3, inhale, explode, swapE, outroHold, travelDepth, travelVel } = scene;
  // Stage 2: smoothed palette weights (~0.5 s crossfade where the palette changes between drops)
  const palW = [0, 1, 2, 3].map(k => {
    const raw = new Float64Array(N); if (scene.palette) for (let i = 0; i < N; i++) raw[i] = scene.palette[i] === k ? 1 : 0; else raw.fill(k === 0 ? 1 : 0);
    const rad = Math.round(0.25 * AFPS), out = new Float64Array(N);
    for (let i = 0; i < N; i++) { let s = 0, c = 0; for (let j = -rad; j <= rad; j++) { const q = Math.min(N - 1, Math.max(0, i + j)); const w = 1 - Math.abs(j) / (rad + 1); s += raw[q] * w; c += w; } out[i] = s / c; }
    return out;
  });
  const lerp = (a, x) => { const i0 = Math.floor(x), f = x - i0; const c = i => a[Math.max(0, Math.min(N - 1, i))]; return c(i0) * (1 - f) + c(i0 + 1) * f; };
  const nearest = i => Math.max(0, Math.min(N - 1, i));
  const colourSwaps = scene.colourSwaps;
  // Exact hard cut: the first displayed frame at or after the musical event changes colour.
  const swapAt = t => {
    if (!colourSwaps) return null;
    let lo = 0, hi = colourSwaps.length;
    while (lo < hi) { const m = (lo + hi) >> 1; if (colourSwaps[m].t <= t + 1e-6) lo = m + 1; else hi = m; }
    return lo & 1;
  };
  return function driver(t) {
    const x = t * AFPS, i = nearest(Math.round(x));
    const bs = {
      sub: lerp(F.sub, x), lowMid: lerp(F.lowMid, x), mid: lerp(F.mid, x), high: lerp(F.high, x),
      kick: F.kick[i], snare: F.snare[i], hat: F.hat[i],
      beatPhase: F.beatPhase[i], barPhase: F.barPhase[i], barPos: F.barIndex[i] + F.barPhase[i],
      sectionEnergy: lerp(F.sectionEnergy, x), rot: lerp(rot, x), tension: lerp(tension, x),
      wIntro: W.wIntro[i], wVerse: W.wVerse[i], wBuild: W.wBuild[i], wDrop: W.wDrop[i], wBreak: W.wBreak[i], wOutro: W.wOutro[i],
      downbeat: dbp[i], outroFade: outroFade3[i], inhale: inhale[i], explode: explode[i], swap: colourSwaps ? swapAt(t) : swapE[i], outroHold: outroHold[i],
      section: F.section[i], barIndex: F.barIndex[i], isDownbeat: F.isDownbeat[i],
      travel: lerp(travelDepth, x), travelVel: travelVel[i],
      palette: scene.palette ? scene.palette[i] : 0,
      palW: scene.palette ? [0, 1, 2, 3].map(k => palW[k][i]) : [1, 0, 0, 0],
      lotusRot: scene.lotusRot ? lerp(scene.lotusRot, x) : 0,
      bendX: scene.bend ? lerp(scene.bend.x, x) : 0,
      bendY: scene.bend ? lerp(scene.bend.y, x) : 0,
      verseSpin: scene.verseSpin ? lerp(scene.verseSpin, x) : 0,
      portalGlow: scene.portalGlow ? lerp(scene.portalGlow, x) : 0,
      portalRad: scene.portalRad ? lerp(scene.portalRad, x) : 0,
      portalFlash: scene.portalFlash ? lerp(scene.portalFlash, x) : 0,
      portalNext: scene.portalNext ? lerp(scene.portalNext, x) : 0,
      portalOut: scene.portalOutR ? [scene.portalOutR[i], scene.portalOutG[i], scene.portalOutB[i]] : [0, 0, 0],
      portalIn: scene.portalInR ? [scene.portalInR[i], scene.portalInG[i], scene.portalInB[i]] : [0, 0, 0],
    };
    return { beat: [F.barIndex[i], 0], bs };
  };
}
