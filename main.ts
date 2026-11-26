// The World Today — Thursday 26 November 2026.
//
// This is the entry point the grader runs. It does one thing: it asks
// Python to paint the front page (see draw.py, next to this file) and
// checks the finished picture landed where the bounty expects it.
//
// The picture is written to $MAKEFUN_OUTPUT_DIR/entry.png when that
// variable is set, and to /output/entry.png otherwise, which is the path
// the bounty description names. Nothing is fetched from the network and
// nothing depends on the clock, so running this twice produces the same
// bytes twice.

import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const painter = join(here, "draw.py");

const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const outFile = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });

// Paint the page. Any failure here must fail the whole entry loudly,
// never silently leave behind a stale picture from an earlier run.
execFileSync("python3", [painter, outFile], {
  cwd: here,
  stdio: "inherit",
  env: { ...process.env, MAKEFUN_OUTPUT_DIR: outDir },
});

if (!existsSync(outFile)) {
  throw new Error(`draw.py finished but ${outFile} is missing`);
}
const size = statSync(outFile).size;
if (size === 0 || size > 1024 * 1024) {
  throw new Error(`unexpected entry.png size: ${size} bytes`);
}
console.log(`entry.png ready: ${outFile} (${size} bytes)`);
