class NuvosMicProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this._targetRate = 16000;
    this._step = sampleRate / this._targetRate;
    this._phase = 0;
    this._lastSample = 0;
    this._frameSize = 320; // 20 ms at 16 kHz
    this._frame = new Int16Array(this._frameSize);
    this._frameOffset = 0;
    this._sumSq = 0;
    this._sampleCount = 0;
  }

  process(inputs) {
    const input = inputs && inputs[0] && inputs[0][0];
    if (!input || !input.length) return true;

    const len = input.length;
    const step = this._step;
    let pos = this._phase;
    const last = this._lastSample;

    while (pos < len) {
      const idx = Math.floor(pos);
      const frac = pos - idx;
      let s0;
      let s1;
      if (idx < 0) {
        s0 = last;
        s1 = input[0];
      } else {
        s0 = input[idx];
        s1 = idx + 1 < len ? input[idx + 1] : s0;
      }
      const val = Math.max(-1, Math.min(1, s0 + (s1 - s0) * frac));
      this._sumSq += val * val;
      this._sampleCount += 1;
      this._frame[this._frameOffset++] = val < 0 ? val * 0x8000 : val * 0x7fff;

      if (this._frameOffset >= this._frameSize) {
        const out = this._frame.slice(0);
        const rms = Math.sqrt(this._sumSq / Math.max(1, this._sampleCount));
        this.port.postMessage({ pcm: out.buffer, rms }, [out.buffer]);
        this._frameOffset = 0;
        this._sumSq = 0;
        this._sampleCount = 0;
      }
      pos += step;
    }

    this._phase = pos - len;
    this._lastSample = input[len - 1];
    return true;
  }
}

class NuvosPlaybackProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this._inRate = 24000;
    this._exactRate = Math.abs(sampleRate - this._inRate) < 1;
    this._step = this._exactRate ? 1 : this._inRate / sampleRate;
    this._ringSize = 24000 * 30;
    this._ring = new Float32Array(this._ringSize);
    this._readIdx = 0;
    this._writeIdx = 0;
    this._avail = 0;
    this._frac = 0;
    this._prevSample = 0;
    this._playing = false;
    this._turnEnded = false;
    this._clearing = false;
    this._prebufferSamples = 2400; // 100 ms at 24 kHz for jitter-free continuous playback
    this._underrunGraceBlocks = Math.ceil((sampleRate * 0.25) / 128);
    this._dryBlocks = 0;

    // Smooth 4 ms linear fade envelope at start, pause, drain, and clear
    this._fadeSamples = Math.max(16, Math.ceil(sampleRate * 0.004));
    this._fadeStep = 1 / this._fadeSamples;
    this._fadeGain = 0;

    // 1st-order DC blocker
    this._dcPrevIn = 0;
    this._dcPrevOut = 0;

    // UI telemetry (~30 ms throttle)
    this._reportEvery = Math.max(256, Math.floor(sampleRate * 0.03));
    this._reportCounter = 0;
    this._rmsSumSq = 0;
    this._rmsCount = 0;
    this._lastPostedPlaying = false;

    this.port.onmessage = (ev) => {
      const msg = ev && ev.data;
      if (!msg || typeof msg !== "object") return;
      if (msg.type === "chunk" && msg.samples) {
        if (this._clearing) {
          this._clearing = false;
          this._readIdx = 0;
          this._writeIdx = 0;
          this._avail = 0;
          this._frac = 0;
          this._fadeGain = 0;
        }
        const f32 =
          msg.samples instanceof Float32Array
            ? msg.samples
            : msg.samples instanceof Int16Array
              ? this._int16ToFloat(msg.samples)
              : new Float32Array(msg.samples);
        this._pushSamples(f32);
        this._clearing = false;
        this._turnEnded = false;
        this._dryBlocks = 0;
      } else if (msg.type === "turnEnd") {
        this._turnEnded = true;
      } else if (msg.type === "clear") {
        this._turnEnded = false;
        this._dryBlocks = 0;
        this._readIdx = 0;
        this._writeIdx = 0;
        this._avail = 0;
        this._frac = 0;
        if (this._playing && this._fadeGain > 0.01) {
          this._clearing = true;
        } else {
          this._resetBuffer();
          this._postState(false, 0, true);
        }
      }
    };
  }

  _int16ToFloat(i16) {
    const out = new Float32Array(i16.length);
    for (let i = 0; i < i16.length; i++) {
      out[i] = i16[i] / 32768.0;
    }
    return out;
  }

  _resetBuffer() {
    this._readIdx = 0;
    this._writeIdx = 0;
    this._avail = 0;
    this._frac = 0;
    this._prevSample = 0;
    this._playing = false;
    this._clearing = false;
    this._dryBlocks = 0;
    this._fadeGain = 0;
    this._dcPrevIn = 0;
    this._dcPrevOut = 0;
    this._rmsSumSq = 0;
    this._rmsCount = 0;
  }

  _pushSamples(f32) {
    if (!f32 || !f32.length) return;
    const cap = this._ringSize;
    let w = this._writeIdx;
    for (let i = 0; i < f32.length; i++) {
      this._ring[w] = f32[i];
      w += 1;
      if (w >= cap) w = 0;
      if (this._avail < cap) {
        this._avail += 1;
      } else {
        this._readIdx += 1;
        if (this._readIdx >= cap) this._readIdx = 0;
      }
    }
    this._writeIdx = w;
  }

  _postState(playing, rms, force = false) {
    if (!force && playing === this._lastPostedPlaying && !playing) return;
    this._lastPostedPlaying = playing;
    this.port.postMessage({ type: "state", playing, rms });
  }

  process(_inputs, outputs) {
    const out = outputs && outputs[0] && outputs[0][0];
    if (!out || !out.length) return true;

    const len = out.length;
    const cap = this._ringSize;
    const ring = this._ring;
    const exactRate = this._exactRate;
    const step = this._step;
    const fadeStep = this._fadeStep;

    if (!this._playing && !this._clearing) {
      if (this._avail >= this._prebufferSamples || (this._turnEnded && this._avail > 0)) {
        this._playing = true;
        this._dryBlocks = 0;
        this._postState(true, -1, true);
      } else {
        out.fill(0);
        if (this._lastPostedPlaying) {
          this._postState(false, 0, true);
        }
        return true;
      }
    }

    let rIdx = this._readIdx;
    let frac = this._frac;
    let avail = this._avail;
    let prevSample = this._prevSample;
    let fade = this._fadeGain;
    let dcIn = this._dcPrevIn;
    let dcOut = this._dcPrevOut;
    let clearedDone = false;
    let consumedAny = false;

    for (let i = 0; i < len; i++) {
      let raw = 0;
      const minNeeded = exactRate ? 1 : 4;
      const hasSample = !this._clearing && (avail >= minNeeded || (this._turnEnded && avail >= 1));

      if (hasSample) {
        consumedAny = true;
        if (exactRate) {
          raw = ring[rIdx];
          prevSample = raw;
          rIdx += 1;
          if (rIdx >= cap) rIdx = 0;
          avail -= 1;
        } else if (avail >= 4) {
          const i1 = rIdx;
          const i2 = rIdx + 1 < cap ? rIdx + 1 : 0;
          const i3 = rIdx + 2 < cap ? rIdx + 2 : (rIdx + 2) - cap;
          const p0 = prevSample;
          const p1 = ring[i1];
          const p2 = ring[i2];
          const p3 = ring[i3];
          const t = frac;
          const t2 = t * t;
          const t3 = t2 * t;
          // 4-point Catmull-Rom cubic interpolation
          raw =
            0.5 *
            (2 * p1 +
              (-p0 + p2) * t +
              (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
              (-p0 + 3 * p1 - 3 * p2 + p3) * t3);
          frac += step;
          while (frac >= 1 && avail > 0) {
            frac -= 1;
            prevSample = ring[rIdx];
            rIdx += 1;
            if (rIdx >= cap) rIdx = 0;
            avail -= 1;
          }
        } else {
          raw = ring[rIdx];
          prevSample = raw;
          rIdx += 1;
          if (rIdx >= cap) rIdx = 0;
          avail -= 1;
        }
        if (fade < 1) {
          fade = Math.min(1, fade + fadeStep);
        }
      } else {
        if (fade > 0) {
          fade = Math.max(0, fade - fadeStep);
        }
        if (this._clearing && fade <= 0) {
          clearedDone = true;
        }
      }

      // 1st-order DC blocker + soft safety clamp
      const dc = raw - dcIn + 0.995 * dcOut;
      dcIn = raw;
      dcOut = dc;
      let sample = dc * fade;
      if (sample > 0.98) sample = 0.98;
      else if (sample < -0.98) sample = -0.98;
      out[i] = sample;

      this._rmsSumSq += sample * sample;
      this._rmsCount += 1;
      this._reportCounter += 1;
    }

    this._readIdx = rIdx;
    this._frac = frac;
    this._avail = avail;
    this._prevSample = prevSample;
    this._fadeGain = fade;
    this._dcPrevIn = dcIn;
    this._dcPrevOut = dcOut;

    if (clearedDone) {
      this._resetBuffer();
      this._turnEnded = false;
      this._postState(false, 0, true);
      return true;
    }

    if (!this._clearing) {
      if (consumedAny || avail > 0) {
        this._dryBlocks = 0;
      } else {
        this._dryBlocks += 1;
        const turnDrained = this._turnEnded && fade <= 0.001;
        const graceExpired = this._dryBlocks >= this._underrunGraceBlocks && fade <= 0.001;
        if (turnDrained || graceExpired) {
          this._resetBuffer();
          this._turnEnded = false;
          this._postState(false, 0, true);
          return true;
        }
      }
    }

    if (this._reportCounter >= this._reportEvery) {
      const rms = Math.sqrt(this._rmsSumSq / Math.max(1, this._rmsCount));
      this._reportCounter = 0;
      this._rmsSumSq = 0;
      this._rmsCount = 0;
      this._postState(this._playing, rms, true);
    }

    return true;
  }
}

registerProcessor("nuvos-mic-processor", NuvosMicProcessor);
registerProcessor("nuvos-playback-processor", NuvosPlaybackProcessor);
