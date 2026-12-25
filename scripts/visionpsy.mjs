// VisiLedger vision runner — QVAC SDK (official Tether on-device runtime).
// Usage: node scripts/visionpsy.mjs <image> <prompt-file> [predict]
// Settings follow tether-ai-research/qvac-visionpsy2 README (greedy, thinking
// off, image before text). ctx_size is lowered to 8192 for laptop RAM; the
// benchmark setting is 131072 — raise it on bigger machines.
import { loadModel, completion, unloadModel, VERBOSITY } from "@qvac/sdk";
import { resolve } from "node:path";
import { readFileSync } from "node:fs";

const [image, promptFile, predictArg] = process.argv.slice(2);
if (!image || !promptFile) {
  console.error("usage: node scripts/visionpsy.mjs <image> <prompt-file> [predict]");
  process.exit(2);
}
const prompt = readFileSync(promptFile, "utf8");
const t0 = Date.now();

const modelId = await loadModel({
  modelSrc: resolve("models/VisionPsy2-850M-q4_k_m-imat.gguf"),
  modelType: "llamacpp-completion",
  modelConfig: {
    projectionModelSrc: resolve("models/mmproj-VisionPsy2-850M-q8.gguf"),
    device: process.env.VISILEDGER_DEVICE || "cpu",
    ctx_size: Number(process.env.VISILEDGER_CTX || 8192),
    "image-min-tokens": 64,
    "image-max-tokens": 16384,
    "image-max-megapixels": 1000,
    image_tile_mode: "disabled",
    verbosity: VERBOSITY.ERROR,
  },
});
console.error(`[visiledger] model loaded in ${((Date.now() - t0) / 1000).toFixed(1)}s`);

const run = completion({
  modelId,
  history: [{
    role: "user",
    content: [
      { type: "media", path: resolve(image) },
      { type: "text", text: prompt },
    ],
  }],
  stream: true,
  generationParams: {
    temp: 0,               // greedy, as in Tether evaluation
    repeat_penalty: 1,     // llama.cpp default; SDK default is 1.1
    predict: Number(predictArg || 1024),
    reasoning_budget: 0,   // thinking off
  },
});

let out = "";
for await (const event of run.events) {
  if (event.type === "contentDelta") { out += event.text; process.stdout.write(event.text); }
}
process.stdout.write("\n");
console.error(`[visiledger] total ${((Date.now() - t0) / 1000).toFixed(1)}s, ${out.length} chars`);
await unloadModel({ modelId });
