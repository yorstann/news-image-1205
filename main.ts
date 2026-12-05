// News image, Saturday 5 December 2026 — grader entrypoint.
//
// Copies the rendered entry.png into the grader's output directory.
// Deterministic, no network, Node stdlib only. Only the *contents* of
// the output directory are cleared, never the directory itself: in
// the grader sandbox /output is a mount the program cannot remove.
import { copyFileSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(here, "output");

mkdirSync(outDir, { recursive: true });
for (const name of readdirSync(outDir)) {
  rmSync(join(outDir, name), { recursive: true, force: true });
}
copyFileSync(join(here, "entry.png"), join(outDir, "entry.png"));
console.log("wrote entry.png to " + outDir);
