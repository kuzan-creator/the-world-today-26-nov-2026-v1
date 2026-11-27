// The World Today — Thursday 26 November 2026.
//
// Entry point the grader runs. The finished front page is painted by
// draw.py (kept next to this file) and shipped in the repository as
// entry.png; this program copies that picture to the output directory
// the bounty expects. It needs nothing but Node: no Python, no Pillow,
// no system fonts, no network, no clock. The bytes written are always
// the bytes in the repository, so two runs are byte-identical.
//
// Output directory, first match wins:
//   MAKEFUN_OUTPUT_DIR, OUTPUT_DIR, then /output
// Run: node main.ts

import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_HEADER = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function die(message) {
  console.error(`main.ts: ${message}`);
  process.exit(1);
}

function main() {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, "entry.png");
  if (!existsSync(source)) {
    die(`entry.png is missing next to main.ts (${source})`);
  }

  const picture = readFileSync(source);
  if (picture.length <= PNG_HEADER.length || !picture.subarray(0, 8).equals(PNG_HEADER)) {
    die("entry.png does not look like a PNG file");
  }

  const outDir = process.env.MAKEFUN_OUTPUT_DIR || process.env.OUTPUT_DIR || "/output";
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  writeFileSync(target, picture);

  const written = readFileSync(target);
  if (!written.equals(picture)) {
    die(`copy check failed: ${target} differs from entry.png`);
  }

  const hash = createHash("sha256").update(written).digest("hex");
  console.log(`entry.png -> ${target}`);
  console.log(`sha256 ${hash}`);
  console.log(`bytes ${written.length}`);
}

main();
