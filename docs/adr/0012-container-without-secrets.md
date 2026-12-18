# ADR 0012: a credential-free container and a compose fallback instead of a live URL

Status: accepted (18 Dec 2026). Evidence: reports/p7/container-run-2026-12-18.txt, docs/deploy/p7-deployment.md.

Context. P7 asks for Docker, CI/CD and a free-tier deploy, with the fallback (plan decision 2, 28 Oct) of a reproducible compose and a recorded demo if free hosting cannot do it. The system's model access is `claude -p` on a logged-in subscription (ADR 0006). Putting that login into an image would put a credential in an artefact that gets pushed and cached; leaving it out means a hosted copy cannot call a model.

Decision.
1. **The image carries no credentials and no model access.** It holds the pinned corpus, retrieval (BM25), the triage graph, the audit trail, the oversight gate and the offline tests. Live triage stays on the owner's machine.
2. **It runs hardened:** non-root (uid 10001), `--network none`, read-only root file system with a tmpfs for /tmp, all capabilities dropped, `no-new-privileges`. The offline checks pass under those flags, which is itself the test that the code needs none of them.
3. **`uv sync --locked` from `uv.lock`**, `uv` pinned to the version used here, so a stale lock fails the build instead of resolving silently.
4. **CI builds the image and runs the same checks** (`container` job). The existing job keeps the eval gate.
5. **No live URL.** Nothing would be served: the system is a CLI, and a hosted copy cannot triage without the credential in point 1.

Result. Local (Colima, aarch64): image 996 MB; 165 tests passed, 1 deselected; `python -m aiact_rag.ingest --verify` reproduces the pin; the committed demo audit chain verifies; uid 10001; with no network a name lookup fails. CI result: see the pull request.

Limits (honest).
- **Not the whole system.** Inspect, CrewAI and the lab harness are not in the image, so three test files and one test are left out and the eval gate does not run in the container. The gate runs in the first CI job.
- **No hybrid retrieval in the image.** The embedding index build was killed for memory (exit 137) in a 4 GB VM; a larger VM would probably fix it but was not tried, and nothing offline needs it.
- **`compose.yaml` was never executed here** (no Compose plugin installed, install not approved). The identical checks ran with `docker run`.
- No image scan, no digest pin on the base image, no signature, no SBOM.
- This is a build-and-run reproducibility result. It is not a deployment, and nothing was measured about running it as a service.
