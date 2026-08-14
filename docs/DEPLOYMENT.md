# Deployment

## Current setup: Google Cloud Compute Engine

The app runs as a persistent `systemd` service on a free-tier GCP `e2-micro` VM. `wsgi.py`
initializes the databases and launches the Gradio GUI bound to `0.0.0.0:7860`.

| | |
|---|---|
| GCP Project | `youtube-product-crew` |
| VM name | `youtube-product-crew-vm` |
| Zone | `us-central1-a` |
| systemd service | `youtube-product-crew.service` |
| App port | `7860` |

### Accessing the GUI

The app's port is **not** exposed to the public internet — it sits behind API keys that can
incur real cost if someone else finds it. Reach it through an SSH tunnel instead:

```bash
gcloud compute ssh youtube-product-crew-vm \
  --project=youtube-product-crew --zone=us-central1-a \
  -- -L 7860:localhost:7860
```

Leave that terminal open, then open `http://localhost:7860` in a browser. Closing the tunnel
only closes your access — the app keeps running on the VM either way.

### Managing the service

The service is `enable`d, so it starts automatically on VM boot and restarts itself on
failure. Nothing needs to be manually started day to day. If something looks wrong:

```bash
# Status
gcloud compute ssh youtube-product-crew-vm --project=youtube-product-crew --zone=us-central1-a \
  --command="sudo systemctl status youtube-product-crew.service"

# Restart (fixes most issues)
gcloud compute ssh youtube-product-crew-vm --project=youtube-product-crew --zone=us-central1-a \
  --command="sudo systemctl restart youtube-product-crew.service"

# Live logs
gcloud compute ssh youtube-product-crew-vm --project=youtube-product-crew --zone=us-central1-a \
  --command="sudo journalctl -u youtube-product-crew.service -f"

# Stop / start manually (stopping saves the small always-on resource usage
# if the app won't be needed for a while)
gcloud compute ssh youtube-product-crew-vm --project=youtube-product-crew --zone=us-central1-a \
  --command="sudo systemctl stop youtube-product-crew.service"
gcloud compute ssh youtube-product-crew-vm --project=youtube-product-crew --zone=us-central1-a \
  --command="sudo systemctl start youtube-product-crew.service"
```

### Deploying code changes

Push to the `logging_and_testing_update` branch on GitHub, then pull and restart on the VM:

```bash
gcloud compute ssh youtube-product-crew-vm --project=youtube-product-crew --zone=us-central1-a \
  --command="cd ~/app && git pull && ~/.local/bin/uv sync && sudo systemctl restart youtube-product-crew.service"
```

### Secrets

`.env` lives directly on the VM at `~/app/.env` — never committed to git (see `.gitignore`).
It holds `OPENAI_API_KEY`, `DEEPSEEK_API_KEY`, and `GOOGLE_API_KEY`, transferred to the VM via
`gcloud compute scp`, not typed into any command (to keep them out of shell history).

### Storage

The VM has a real, persistent 30GB disk — GCP's Always Free allotment. `cache/` (research
result caching) and the cost/metrics SQLite databases (`cost_database.py`, `metrics_database.py`,
`database.py`, `affiliate_database.py`) persist normally across service restarts and VM
reboots. This durability was the deciding factor over the alternatives below, which only offer
ephemeral or paid-tier storage for a plain, always-on Python process.

### Free tier

The `e2-micro` instance and its 30GB standard persistent disk are covered by GCP's Always Free
tier as long as it stays in `us-west1`, `us-central1`, or `us-east1` (this project uses
`us-central1-a`) and there is only one such instance per billing account. A billing account
with a card on file is required to activate the tier, but nothing is charged while usage stays
within it.

---

## History: why not Render or Hugging Face Spaces

- **Render** was the original host. The account was suspended, prompting this migration.
  `render.yaml` in the repo root is a leftover from that deployment and is no longer used.
- **Hugging Face Spaces** was tried next. A Space got building and running, but hit two
  problems in sequence:
  1. A `datetime.UTC` import error — `datetime.UTC` was only added in Python 3.11, but HF's
     default Space runtime was Python 3.10. Fixed permanently in source by switching to
     `timezone.utc` throughout `src/` (works on 3.10 through 3.13).
  2. A platform wall with no code fix: HF's free personal-account tier does not support Gradio
     apps on CPU Basic hardware — only **ZeroGPU** (built for on-demand GPU-inference demos,
     not a fit for a plain API-calling app like this one) or a paid PRO subscription. The Space
     (`huggingface.co/spaces/StevenTikas/YT_product_crew`) still exists but is **paused** to
     avoid any billing risk, and is not the active deployment.

## Alternatives considered and not used

- **Vercel:** serverless functions only, no persistent process for Gradio's queue/session
  state, and no durable local filesystem for the SQLite databases.
- **Cloud Run:** would work for the app itself, but only stays free if allowed to scale to
  zero between visits — and the local filesystem resets each time that happens, which breaks
  the same SQLite persistence this app relies on. Avoiding that would mean keeping an instance
  always warm, which is not free.
