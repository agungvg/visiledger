# POC notes

Verified live 2026-12-25:
- Hackathon: VisionPsy Hackathon, DoraHacks, submissions 11 Jan 2027 12:00
  UTC – 17 Jan 2027 16:00 UTC; prizes 1250/750/500 + 250 Community Reach
  USDT; tracks: 01 Everyday apps, 02 Computer use, 03 Fine-tuning for
  games; judging 40 task / 25 VisionPsy2 contribution / 20 reproducibility /
  10 difficult cases / 5 demo. Required: public repo, ≤2-min demo video
  incl. tricky case, RESULTS file (3 examples for Track 01).
- Model: `qvac/VisionPsy2-850M` and `qvac/VisionPsy2-850M-GGUF` on Hugging
  Face — public, ungated (`gated: false`, `private: false` via HF API),
  Apache-2.0. GGUF q4_k_m-imat (464 MB) + mmproj q8 (114 MB) ≈ 578 MB.
  Runtimes: Transformers / vLLM / llama.cpp / QVAC SDK (@qvac/sdk 0.24.0
  tested by Tether). Settings: image before text, enable_thinking=False,
  greedy.
- This repo: verifier + agent + CLI + MCP + web demo built and unit-tested
  (9/9). Live model run paused pending owner approval to execute the
  downloaded QVAC runtime on this VM (see RESULTS.md status note); the
  one-command path is in README and takes ~6 min of download at observed
  speed (~1.7 MB/s) plus inference.

Not done / gaps: live raw model replies in RESULTS.md; YouTube upload of
demo video (owner account); DoraHacks registration/submission (owner,
in-window); Community Reach post (owner, optional 250 USDT).
