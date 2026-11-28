// Melody in Frame — entrypoint.
// Copies the committed entry.png to /output/entry.png.
//
// Safety rule learned the hard way: clear ONLY the *contents* of /output
// (readdir + per-entry rm). NEVER remove /output itself — a previous entry
// was rejected because rmSync(outDir, { recursive: true }) deleted the
// grader's mount point. Node 22 stdlib only, no dependencies, no network.
import { chmodSync, copyFileSync, existsSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.OUTPUT_DIR ?? "/output";
const out = join(outDir, "entry.png");

if (!existsSync(src)) {
  throw new Error(`entry.png not found next to main.ts: ${src}`);
}

if (!existsSync(outDir)) {
  mkdirSync(outDir, { recursive: true });
}

// Clear only the contents of /output, never /output itself.
for (const entry of readdirSync(outDir)) {
  rmSync(join(outDir, entry), { recursive: true, force: true });
}

copyFileSync(src, out);
chmodSync(out, 0o644);
console.log(`wrote ${out}`);
