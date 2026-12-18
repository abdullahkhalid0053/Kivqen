class NuvosMicProcessor extends AudioWorkletProcessor {
  constructor() {
    super();
    this._bufferSize = 1024;
    this._buffer = new Float32Array(this._bufferSize);
    this._offset = 0;
  }

  process(inputs) {
    const input = inputs && inputs[0] && inputs[0][0];
    if (!input || !input.length) return true;

    let readOffset = 0;
    while (readOffset < input.length) {
      const remaining = this._bufferSize - this._offset;
      const toCopy = Math.min(remaining, input.length - readOffset);
      this._buffer.set(input.subarray(readOffset, readOffset + toCopy), this._offset);
      this._offset += toCopy;
      readOffset += toCopy;

      if (this._offset >= this._bufferSize) {
        const chunk = this._buffer.slice(0);
        this.port.postMessage(chunk.buffer, [chunk.buffer]);
        this._offset = 0;
      }
    }
    return true;
  }
}

registerProcessor("nuvos-mic-processor", NuvosMicProcessor);
