# Patram image reader

Use a CUDA PyTorch runtime with access to [Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B). The reader loads pinned remote code and uses NF4 on a single T4. Authenticate with a Hugging Face read token through the private notebook prompt or a local Hugging Face login. Never commit a token.

    python -m pip install -r reader/gpu.txt
    python -m reader --manifest data/dev/manifest.jsonl --output dev-open.jsonl --limit 10 --check
    python -m reader --manifest data/dev/manifest.jsonl --output dev-open.jsonl --limit 10

The first command after installation checks image hashes without loading a GPU model. Remove the limit for all pages. Add --second to check uncertain pages again with an enlarged header. Both notebooks start with ten pages and leave rereading off. Select this setting before freezing.

The reader sees image pixels and the prompt only. The manifest must contain exactly the five public keys described in schemas/README.md. Output contains the raw model response, parsed fields, per-token greedy log probabilities including formatting, their geometric mean probability, inference seconds excluding model initialization, prompt hashes and runtime versions. Confidence is a ranking signal, not a calibrated probability of correctness. Empty or malformed responses produce null evidence fields. Each second reading has its own raw evidence and timing.

Re-run the same command in the same working directory to resume. Individual raw responses are saved atomically in .patram-cache beside the output file. The cache key binds the encoded image digest, prompt digest, model revision, view, token limit and quantization mode. The output JSONL is rebuilt from cache in manifest order. Cached seconds refer to the original inference, not replay time. Keep the cache private.
