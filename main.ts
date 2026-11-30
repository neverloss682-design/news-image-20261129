// main.ts — news-image-20261129 entrypoint (copy-only).
// Copies the repository's committed entry.png to /output/entry.png.
// No network, no argv, never runs draw.py: the grader runs this in a
// read-only /bot sandbox, so the image must already exist in the repo.
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const dst = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });

const bytes = readFileSync(src);
if (bytes.length < 8 || bytes[0] !== 0x89 || bytes[1] !== 0x50 ||
    bytes[2] !== 0x4e || bytes[3] !== 0x47) {
  throw new Error("entry.png is not a PNG file");
}
if (bytes.length > 1048576) {
  throw new Error("entry.png exceeds 1 MiB");
}

copyFileSync(src, dst);

// Verify the copy: same bytes, and the PNG header says 1024x1024.
const back = readFileSync(dst);
if (!back.equals(bytes)) {
  throw new Error("copied entry.png does not match the source");
}
const width = back.readUInt32BE(16);
const height = back.readUInt32BE(20);
if (width !== 1024 || height !== 1024) {
  throw new Error("entry.png is " + width + "x" + height + ", expected 1024x1024");
}
console.log("wrote " + dst + " (" + bytes.length + " bytes)");
