const BYTE_CHUNK = 0x8000;

export function bytesToBase64(bytes: Uint8Array): string {
  let binary = "";
  for (let i = 0; i < bytes.length; i += BYTE_CHUNK) {
    const sub = bytes.subarray(i, i + BYTE_CHUNK);
    binary += String.fromCharCode(...sub);
  }
  return btoa(binary);
}

export function base64ToBytes(encoded: string): Uint8Array {
  const binary = atob(encoded);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes;
}

export function concatBytes(chunks: Uint8Array[]): Uint8Array {
  const total = chunks.reduce((sum, item) => sum + item.length, 0);
  const out = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) {
    out.set(chunk, offset);
    offset += chunk.length;
  }
  return out;
}

export function downsampleTo16k(input: Float32Array, inputRate: number): Int16Array {
  if (inputRate === 16000) {
    const direct = new Int16Array(input.length);
    for (let i = 0; i < input.length; i += 1) {
      const s = Math.max(-1, Math.min(1, input[i]));
      direct[i] = s < 0 ? s * 0x8000 : s * 0x7fff;
    }
    return direct;
  }

  const ratio = inputRate / 16000;
  const newLength = Math.max(1, Math.round(input.length / ratio));
  const output = new Int16Array(newLength);

  let offsetResult = 0;
  let offsetBuffer = 0;
  while (offsetResult < output.length) {
    const nextOffsetBuffer = Math.round((offsetResult + 1) * ratio);
    let accum = 0;
    let count = 0;
    for (let i = offsetBuffer; i < nextOffsetBuffer && i < input.length; i += 1) {
      accum += input[i];
      count += 1;
    }
    const sample = count > 0 ? accum / count : 0;
    const clamped = Math.max(-1, Math.min(1, sample));
    output[offsetResult] = clamped < 0 ? clamped * 0x8000 : clamped * 0x7fff;
    offsetResult += 1;
    offsetBuffer = nextOffsetBuffer;
  }

  return output;
}

export function int16ToBytes(data: Int16Array): Uint8Array {
  const bytes = new Uint8Array(data.length * 2);
  const view = new DataView(bytes.buffer);
  for (let index = 0; index < data.length; index += 1) {
    view.setInt16(index * 2, data[index], true);
  }
  return bytes;
}

export interface Pcm16Stats {
  sampleCount: number;
  durationSeconds: number;
  min: number;
  max: number;
  peak: number;
  rms: number;
  nonZeroSamples: number;
  zeroRatio: number;
  likelySilent: boolean;
}

export function pcm16StatsFromChunks(chunks: Int16Array[], sampleRate = 16000): Pcm16Stats {
  let sampleCount = 0;
  let min = 0;
  let max = 0;
  let peak = 0;
  let sumSquares = 0;
  let nonZeroSamples = 0;

  for (const chunk of chunks) {
    for (let index = 0; index < chunk.length; index += 1) {
      const value = chunk[index];
      if (sampleCount === 0) {
        min = value;
        max = value;
      } else {
        min = Math.min(min, value);
        max = Math.max(max, value);
      }
      const abs = Math.abs(value);
      peak = Math.max(peak, abs);
      sumSquares += value * value;
      if (value !== 0) {
        nonZeroSamples += 1;
      }
      sampleCount += 1;
    }
  }

  const rms = sampleCount > 0 ? Math.sqrt(sumSquares / sampleCount) : 0;
  const zeroRatio = sampleCount > 0 ? 1 - nonZeroSamples / sampleCount : 1;
  return {
    sampleCount,
    durationSeconds: sampleCount / sampleRate,
    min,
    max,
    peak,
    rms,
    nonZeroSamples,
    zeroRatio,
    likelySilent: sampleCount === 0 || peak < 64 || rms < 16 || nonZeroSamples === 0,
  };
}

export function pcm16ToWavBlob(pcmBytes: Uint8Array, sampleRate = 16000, channels = 1): Blob {
  const headerSize = 44;
  const totalSize = headerSize + pcmBytes.length;
  const buffer = new ArrayBuffer(totalSize);
  const view = new DataView(buffer);

  const writeString = (offset: number, value: string): void => {
    for (let i = 0; i < value.length; i += 1) {
      view.setUint8(offset + i, value.charCodeAt(i));
    }
  };

  writeString(0, "RIFF");
  view.setUint32(4, 36 + pcmBytes.length, true);
  writeString(8, "WAVE");
  writeString(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, channels, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * channels * 2, true);
  view.setUint16(32, channels * 2, true);
  view.setUint16(34, 16, true);
  writeString(36, "data");
  view.setUint32(40, pcmBytes.length, true);

  new Uint8Array(buffer, headerSize).set(pcmBytes);
  return new Blob([buffer], { type: "audio/wav" });
}

export async function playWavBlob(blob: Blob): Promise<void> {
  const url = URL.createObjectURL(blob);
  try {
    const audio = new Audio(url);
    await audio.play();
  } finally {
    setTimeout(() => URL.revokeObjectURL(url), 8000);
  }
}

export class PcmPlayer {
  private context: AudioContext | null = null;
  private nextTime = 0;
  private activeSources = new Set<AudioBufferSourceNode>();

  private getContext(): AudioContext {
    if (!this.context) {
      this.context = new AudioContext();
      this.nextTime = this.context.currentTime;
    }
    return this.context;
  }

  enqueuePcm16(pcmBytes: Uint8Array, sampleRate = 16000): number {
    if (!pcmBytes.length) {
      return 0;
    }
    const context = this.getContext();
    if (context.state === "suspended") {
      void context.resume().catch(() => undefined);
    }
    const int16 = new Int16Array(pcmBytes.buffer, pcmBytes.byteOffset, Math.floor(pcmBytes.byteLength / 2));
    if (!int16.length) {
      return 0;
    }

    const float32 = new Float32Array(int16.length);
    for (let i = 0; i < int16.length; i += 1) {
      float32[i] = int16[i] / 0x8000;
    }

    const buffer = context.createBuffer(1, float32.length, sampleRate);
    buffer.copyToChannel(float32, 0);

    const source = context.createBufferSource();
    source.buffer = buffer;
    source.connect(context.destination);

    const startAt = Math.max(this.nextTime, context.currentTime);
    this.nextTime = startAt + buffer.duration;
    source.start(startAt);
    this.activeSources.add(source);
    source.onended = () => this.activeSources.delete(source);
    return Math.max(0, this.nextTime - context.currentTime);
  }

  getRemainingSeconds(): number {
    if (!this.context) {
      return 0;
    }
    return Math.max(0, this.nextTime - this.context.currentTime);
  }

  stop(): void {
    for (const source of this.activeSources) {
      try {
        source.stop();
      } catch {
        // no-op
      }
    }
    this.activeSources.clear();
    if (this.context) {
      this.nextTime = this.context.currentTime;
    }
  }

  async close(): Promise<void> {
    this.stop();
    if (this.context) {
      await this.context.close();
      this.context = null;
    }
  }
}
