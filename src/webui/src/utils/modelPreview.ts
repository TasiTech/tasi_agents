const embeddedUri = /^data:(?:application\/(?:octet-stream|gltf-buffer)|image\/(?:png|jpeg|webp|avif|ktx2))?;base64,/i;

export class ExternalModelResources extends Error {}

export function localGltfSource(bytes: ArrayBuffer, binary: boolean): ArrayBuffer | string {
  const decoder = new TextDecoder();
  let json: string;
  if (binary) {
    if (bytes.byteLength < 20) throw new Error("Invalid GLB header");
    const view = new DataView(bytes);
    const length = view.getUint32(12, true);
    if (view.getUint32(0, true) !== 0x46546c67 || view.getUint32(4, true) !== 2 ||
        view.getUint32(8, true) !== bytes.byteLength || view.getUint32(16, true) !== 0x4e4f534a ||
        length > bytes.byteLength - 20) throw new Error("Invalid GLB header");
    json = decoder.decode(new Uint8Array(bytes, 20, length));
  } else {
    json = decoder.decode(bytes);
  }
  const document = JSON.parse(json) as {
    buffers?: { uri?: unknown }[];
    images?: { uri?: unknown }[];
    accessors?: { count?: number }[];
  };
  for (const { uri } of [...(document.buffers || []), ...(document.images || [])]) {
    if (uri !== undefined && (typeof uri !== "string" || !embeddedUri.test(uri))) throw new ExternalModelResources();
  }
  let entries = 0;
  for (const { count } of document.accessors || []) {
    if (typeof count !== "number" || !Number.isSafeInteger(count) || count < 0 || count > 2_000_000) {
      throw new Error("Invalid model accessor");
    }
    entries += count;
    if (entries > 8_000_000) throw new Error("Model exceeds preview geometry limit");
  }
  return binary ? bytes : json;
}
