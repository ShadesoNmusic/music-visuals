// export-offline.js — pass 12: offline deterministic TikTok-safe MP4 export.
// Renders each frame at t = start + n/30 via window.__setTime, encodes H.264 with WebCodecs
// VideoEncoder, encodes AAC from the decoded AudioBuffer (native AudioEncoder where it can do
// AAC, otherwise the vendored FFmpeg AAC-LC WASM encoder), and muxes with vendored mp4-muxer
// (fastStart 'in-memory' => moov before mdat, non-fragmented).

import { Muxer, ArrayBufferTarget } from './vendor/mp4-muxer.mjs';

export const EXPORT_FPS = 30;
const V_BITRATE_1080 = 12_000_000;
const V_BITRATE_720 = 8_000_000;
const A_BITRATE = 192_000;
const KEYFRAME_EVERY = 60; // 2 s

export async function probeOfflineSupport() {
  const out = { videoEncoder: typeof VideoEncoder === 'function' && typeof VideoFrame === 'function', h264: null, nativeAac: false, wasmAac: true };
  if (!out.videoEncoder) return out;
  for (const [w, h, br, codec] of [[1080, 1920, V_BITRATE_1080, 'avc1.640028'], [720, 1280, V_BITRATE_720, 'avc1.64001f']]) {
    try {
      const s = await VideoEncoder.isConfigSupported({ codec, width: w, height: h, bitrate: br, framerate: EXPORT_FPS, avc: { format: 'avc' } });
      if (s.supported) { out.h264 = { width: w, height: h, bitrate: br, codec }; break; }
    } catch (e) { /* unsupported */ }
  }
  return out;
}

async function nativeAacSupported(sampleRate, channels) {
  if (typeof AudioEncoder !== 'function' || typeof AudioData !== 'function') return false;
  try {
    const s = await AudioEncoder.isConfigSupported({ codec: 'mp4a.40.2', sampleRate, numberOfChannels: channels, bitrate: A_BITRATE });
    return !!s.supported;
  } catch (e) { return false; }
}

// ---------- audio ----------
function ascBytes(sampleRate, channels) {
  const table = [96000, 88200, 64000, 48000, 44100, 32000, 24000, 22050, 16000, 12000, 11025, 8000, 7350];
  const fi = Math.max(0, table.indexOf(sampleRate));
  return new Uint8Array([(2 << 3) | (fi >> 1), ((fi & 1) << 7) | (channels << 3)]);
}

function splitAdts(bytes) {
  const frames = [];
  let i = 0;
  while (i + 7 <= bytes.length) {
    if (bytes[i] !== 0xff || (bytes[i + 1] & 0xf0) !== 0xf0) throw new Error('AAC: bad ADTS sync at ' + i);
    const headerLen = (bytes[i + 1] & 1) ? 7 : 9;
    const len = ((bytes[i + 3] & 3) << 11) | (bytes[i + 4] << 3) | (bytes[i + 5] >> 5);
    if (len < headerLen || i + len > bytes.length) throw new Error('AAC: bad ADTS frame length');
    frames.push(bytes.subarray(i + headerLen, i + len));
    i += len;
  }
  return frames;
}

function concatBytes(arrs) {
  let n = 0; for (const a of arrs) n += a.length;
  const out = new Uint8Array(n); let o = 0;
  for (const a of arrs) { out.set(a, o); o += a.length; }
  return out;
}

// Returns { frames: [Uint8Array raw AAC], description, priming, encoder }
async function encodeAudio({ buffer, startSample, endSample, gain, channels, onProgress, cancelled }) {
  const sr = buffer.sampleRate;
  const total = Math.max(0, endSample - startSample);
  const planar = [];
  for (let c = 0; c < channels; c++) {
    const src = buffer.getChannelData(Math.min(c, buffer.numberOfChannels - 1));
    const dst = new Float32Array(total);
    for (let i = 0; i < total; i++) dst[i] = src[startSample + i] * gain;
    planar.push(dst);
  }
  // pass 12b: prefer the tested WASM AAC encoder everywhere; native AudioEncoder only if WASM fails to load.
  let wasmAac = null;
  try { wasmAac = (await import('./vendor/aac-encode.js')).default; } catch (e) { console.warn('WASM AAC unavailable', e); }
  if (!wasmAac && await nativeAacSupported(sr, channels)) {
    const frames = [];
    let description = null, err = null;
    const enc = new AudioEncoder({
      output: (chunk, meta) => {
        const d = new Uint8Array(chunk.byteLength); chunk.copyTo(d);
        frames.push({ data: d, ts: chunk.timestamp });
        if (!description && meta && meta.decoderConfig && meta.decoderConfig.description) description = new Uint8Array(meta.decoderConfig.description);
      },
      error: (e) => { err = e; },
    });
    enc.configure({ codec: 'mp4a.40.2', sampleRate: sr, numberOfChannels: channels, bitrate: A_BITRATE });
    const step = 1024 * 16;
    for (let off = 0; off < total; off += step) {
      if (cancelled()) { enc.close(); throw new Error('cancelled'); }
      const n = Math.min(step, total - off);
      const data = new Float32Array(n * channels);
      for (let c = 0; c < channels; c++) data.set(planar[c].subarray(off, off + n), c * n);
      const ad = new AudioData({ format: 'f32-planar', sampleRate: sr, numberOfFrames: n, numberOfChannels: channels, timestamp: Math.round(off * 1e6 / sr), data });
      enc.encode(ad); ad.close();
      onProgress(Math.min(1, (off + n) / Math.max(1, total)));
      if (enc.encodeQueueSize > 16) await new Promise(r => setTimeout(r, 0));
    }
    await enc.flush(); enc.close();
    if (err) throw err;
    // Native encoders: keep encoder timestamps; priming is not trimmed (reported as a limit).
    return { frames: frames.map(f => f.data), timestamps: frames.map(f => f.ts), description: description || ascBytes(sr, channels), priming: 0, encoder: 'native AudioEncoder' };
  }
  if (!wasmAac) throw new Error('no AAC encoder available');
  const enc = await wasmAac({ sampleRate: sr, channels, bitrate: A_BITRATE / 1000, profile: 'lc' });
  const parts = [];
  const step = 1024 * 32;
  for (let off = 0; off < total; off += step) {
    if (cancelled()) { enc.free(); throw new Error('cancelled'); }
    const n = Math.min(step, total - off);
    parts.push(await enc.encode(planar.map(p => p.subarray(off, off + n))));
    onProgress(Math.min(1, (off + n) / Math.max(1, total)));
    await new Promise(r => setTimeout(r, 0));
  }
  parts.push(await enc.flush());
  const priming = typeof enc.priming === 'number' ? enc.priming : 1024;
  let frames = splitAdts(concatBytes(parts));
  // Drop whole priming frames so the audio starts aligned with the video (1024-sample encoder delay = 1 frame).
  const drop = Math.floor(priming / 1024);
  frames = frames.slice(drop);
  return { frames, timestamps: null, description: ascBytes(sr, channels), priming, encoder: 'FFmpeg AAC-LC WASM' };
}

// ---------- main ----------
export async function exportOffline(o) {
  const { canvas, buffer, start, end, gain = 1, onProgress = () => {}, cancelled = () => false, stopped = () => false } = o;  // pass 13: stopped = Stop & Save (finalise what is rendered)
  const t0 = performance.now();
  const support = await probeOfflineSupport();
  if (!support.videoEncoder || !support.h264) throw new Error('offline export unsupported');
  let { width: W, height: H, bitrate, codec } = support.h264;
  // Test-only override (window.__exportTestSize = [w, h]); unset in normal use.
  const ts = (typeof window !== 'undefined') ? window.__exportTestSize : null;
  if (Array.isArray(ts) && ts[0] > 0 && ts[1] > 0) {
    W = ts[0] | 0; H = ts[1] | 0;
    bitrate = Math.round(V_BITRATE_1080 * (W * H) / (1080 * 1920));
    codec = 'avc1.640028';
  }
  const sr = buffer.sampleRate;
  const channels = Math.min(2, Math.max(1, buffer.numberOfChannels));
  const startFrame = Math.round(start * EXPORT_FPS);
  const endT = Math.min(buffer.duration, end == null ? buffer.duration : end);
  const endFrame = Math.round(endT * EXPORT_FPS);
  const nFrames = Math.max(1, endFrame - startFrame);
  const startSample = Math.round(startFrame / EXPORT_FPS * sr);

  const muxer = new Muxer({
    target: new ArrayBufferTarget(),
    video: { codec: 'avc', width: W, height: H, frameRate: EXPORT_FPS },
    audio: { codec: 'aac', numberOfChannels: channels, sampleRate: sr },
    fastStart: 'in-memory',
    firstTimestampBehavior: 'strict',
  });

  // video: render at the live canvas size (same pixels as live playback) and scale into the export
  // frame (1080x1920, or 720x1280) on a 2D canvas. Resizing the GL canvas would change the rendered
  // detail and costs about 4x more per frame at 1080x1920 on software GL.
  window.__renderScale?.lock(true);
  const out = document.createElement('canvas');
  out.width = W; out.height = H;
  const octx = out.getContext('2d', { alpha: false });
  octx.imageSmoothingEnabled = true; octx.imageSmoothingQuality = 'high';
  let vencErr = null;
  const venc = new VideoEncoder({
    output: (chunk, meta) => muxer.addVideoChunk(chunk, meta),
    error: (e) => { vencErr = e; },
  });
  let done = 0, stoppedEarly = false;
  try {
    venc.configure({ codec, width: W, height: H, bitrate, framerate: EXPORT_FPS, avc: { format: 'avc' }, latencyMode: 'quality' });
    for (let n = 0; n < nFrames; n++) {
      if (cancelled()) throw new Error('cancelled');
      if (stopped() && done > 0) { stoppedEarly = true; break; }   // pass 13: Stop & Save
      if (vencErr) throw vencErr;
      const f = startFrame + n;
      window.__setTime(f / EXPORT_FPS);
      octx.drawImage(canvas, 0, 0, W, H);
      const vf = new VideoFrame(out, { timestamp: Math.round(n * 1e6 / EXPORT_FPS), duration: Math.round((n + 1) * 1e6 / EXPORT_FPS) - Math.round(n * 1e6 / EXPORT_FPS) });
      venc.encode(vf, { keyFrame: n % KEYFRAME_EVERY === 0 });
      vf.close();
      done = n + 1;
      if (venc.encodeQueueSize > 4 || n % 5 === 4) {
        onProgress(0.15 + 0.83 * done / nFrames, 'video');
        while (venc.encodeQueueSize > 4) await new Promise(r => setTimeout(r, 2));
        await new Promise(r => setTimeout(r, 0));
      }
    }
    onProgress(0.98, 'mux');
    await venc.flush();
    if (vencErr) throw vencErr;
  } finally {
    try { if (venc.state !== 'closed') venc.close(); } catch (e) {}
    window.__renderScale?.lock(false);
  }
  if (cancelled()) throw new Error('cancelled');
  const nOut = done;
  if (nOut < 1) throw new Error('cancelled');
  const endSample = Math.min(buffer.length, Math.round((startFrame + nOut) / EXPORT_FPS * sr));
  // pass 13: audio after video, trimmed to the frames actually rendered (Stop & Save)
  const au = await encodeAudio({ buffer, startSample, endSample, gain, channels, cancelled, onProgress: f => onProgress(0.15 * f, 'audio') });
  const frameDurUs = 1024 * 1e6 / sr;
  const maxAudioUs = nOut / EXPORT_FPS * 1e6;
  for (let i = 0; i < au.frames.length; i++) {
    const ts = au.timestamps ? au.timestamps[i] - (au.timestamps[0] || 0) : Math.round(i * frameDurUs);
    if (ts >= maxAudioUs + frameDurUs) break; // don't run past the video
    muxer.addAudioChunkRaw(au.frames[i], 'key', Math.max(0, Math.round(ts)), Math.round(frameDurUs),
      i === 0 ? { decoderConfig: { codec: 'mp4a.40.2', sampleRate: sr, numberOfChannels: channels, description: au.description } } : undefined);
  }

  // pass 12b: never ship a silent file. Require real audio chunks covering the video, and non-silent source.
  {
    const expected = Math.floor((endSample - startSample) / 1024);
    let peak = 0;
    for (let c = 0; c < channels && peak < 1e-4; c++) { const d = buffer.getChannelData(Math.min(c, buffer.numberOfChannels - 1)); for (let i = startSample; i < endSample; i += 64) { const v = Math.abs(d[i]); if (v > peak) peak = v; } }
    if (!au.frames.length || au.frames.length < expected * 0.9) throw new Error('audio encode produced ' + au.frames.length + '/' + expected + ' AAC frames');
    if (peak > 1e-4 && !au.frames.some(f => f.length > 16)) throw new Error('audio encode produced only empty frames');
  }


  if (cancelled()) throw new Error('cancelled');
  muxer.finalize();
  const blob = new Blob([muxer.target.buffer], { type: 'video/mp4' });
  onProgress(1, 'done');
  return { blob, mime: 'video/mp4', width: W, height: H, frames: nOut, startFrame, bitrate, audioEncoder: au.encoder, stoppedEarly, seconds: (performance.now() - t0) / 1000 };
}
