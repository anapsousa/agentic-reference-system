# P7: deployment, what was built and the EU path (18 Dec 2026)

Nothing here was bought, signed up for or deployed to a remote host.

## What exists

- `Dockerfile` and `compose.yaml`: a reproducible, credential-free image of the core system (retrieval, triage graph, audit trail, oversight gate) with its offline checks. Python 3.14 slim, pinned `uv` 0.14.0, `uv sync --locked`, non-root user (uid 10001).
- Run with no network, a read-only file system, all capabilities dropped and `no-new-privileges`. Evidence: `reports/p7/container-run-2026-12-18.txt` (165 tests passed and 1 deselected, corpus pin reproduced, audit chain intact, uid 10001, DNS fails with the network off). Built and run with Colima on aarch64; CI builds it on x86 (`container` job in `.github/workflows/ci.yml`).
- Image size 996 MB. No attempt was made to shrink it.

## What does not exist, and why

- **No live URL.** Plan decision 2 said free hosting only, with a reproducible compose and a recorded demo as the fallback. The system is a command-line tool whose model calls go through `claude -p` on a logged-in subscription. That CLI and its login are not in the image on purpose (no secrets in an image), so a hosted copy could not triage anything, and a free host would add cost-free uptime for nothing to serve. The fallback applies.
- **No live triage in the container, and no hybrid retrieval.** The dense index build ran out of memory in a 4 GB VM (exit 137), so the image carries no embedding model. Offline services use BM25 over the pinned corpus.
- **`compose.yaml` was not run on this machine.** The Homebrew `docker` package has no Compose plugin and installing `docker-compose` was not approved. The same checks ran with plain `docker run` and the same flags. CI uses `docker run` too. Treat the compose file as unverified until someone runs it.
- Image is not scanned for vulnerabilities, not pinned by digest and not signed.

## EU path, and what it would cost

Prices below were searched on 18 Dec 2026 in third-party and vendor pages. They conflict in places, so each is marked. Verify on the vendor page before relying on any of them. The EUR figures use an **assumed** rate of 0.92 EUR per USD that was not looked up.

**1. Model calls (the real cost, and the real data-residency question).**
- Measured on the lab harness, haiku-5-5, 96 triages per run: $0.0034 to $0.0062 per triage, API-equivalent as reported by `claude -p` (the runs are billed to a subscription, not to this figure). At 1,000 triages a month that is about $3.40 to $6.20, roughly EUR 3.10 to 5.70 at the assumed rate.
- Keeping the description inside the EU needs an EU-scoped inference endpoint. Amazon Bedrock documents EU geographic cross-Region inference for Claude (for example a profile `eu.anthropic.claude-sonnet-5` whose destination Regions are all in the EU), and Anthropic's own page says regional processing within the EU/EEA is supported through cloud partners. Which Claude models are on an EU profile, and the EU price premium if any, were **not found**; one search result lists Sonnet 5 at $3/$15 per million input/output tokens, from a snapshot that may be stale.
- Using it means replacing the `claude -p` provider with a Bedrock client: new code and new dependencies, a reviewed piece of work, not done.

**2. Hosting the container.** Only needed if the tool becomes a service.
- Hetzner Cloud, EU locations (Nuremberg, Falkenstein, Helsinki): smallest shared plan quoted at EUR 5.49 to 5.99 per month excluding VAT, plus about EUR 0.50 for IPv4. One source says the cheapest plan was unavailable to order after the 15 June 2026 price change. Sources disagree; unverified.
- Fly.io: most sources say there is no standing free tier and that new accounts get a short trial; one source lists a "Free plan" changelog entry dated 23 Nov 2026 whose content was not read. Unverified. No Amsterdam or Paris prices found.

**3. Not priced.** VAT, backups, monitoring, a model-provider data processing agreement, a transfer assessment, and the time to operate it.

## Sources (searched 18 Dec 2026)

- Hetzner price adjustment: https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/
- Hetzner plans (third-party review): https://www.bitdoze.com/hetzner-cloud-cost-optimized-plans/
- Fly.io (third-party pricing summaries): https://temps.sh/blog/fly-io-pricing-2026
- Fly.io free plan changelog (title only seen): https://fly.io/changelog/introducing-the-free-plan.md
- Bedrock regional availability: https://docs.aws.amazon.com/bedrock/latest/userguide/models-region-compatibility.html
- Bedrock EU cross-Region inference: https://aws.amazon.com/blogs/machine-learning/unlocking-ai-flexibility-in-europe-a-guide-to-cross-region-inference-for-eu-data-processing-and-model-access/
- Anthropic regional processing: https://claude.com/regional-compliance
