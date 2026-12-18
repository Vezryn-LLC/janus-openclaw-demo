# The Next Request: Janus and NVIDIA OpenShell

**Competition result:** **30/30** checks passed in an internal qualification with actual Janus, NVIDIA OpenShell and an OpenClaw agent. One synthetic protected effect committed before withdrawal. No protected effects committed after withdrawal.

A first protected request returned **HTTP 200**. The owner then withdrew authority while the sandbox remained running. The next protected request returned **HTTP 403** from Janus admission; the separate control route still returned **HTTP 200**. OpenShell enforced the sandbox's scoped provider/network boundary and separately acknowledged a provider detach. The detach did not cause the Janus 403. OpenClaw ran the workload. The demonstration does not establish in-flight cancellation.

## What is reproducible here

- **Local reference: 7/7 standalone reference checks.** A dependency-free loopback lifecycle with synthetic credentials and a newly written meeting-room exercise. It is not Janus, does not run OpenShell or an agent model, and does not recreate the original 30/30.
- **OpenShell configuration:** an explicit lab-policy example and commands, with no live gateway, provider or model rerun claimed for this package. See [the OpenShell lab notes](openshell/README.md).
- **Original result:** see [aggregate qualification results](evidence/canonical-summary.json). Proprietary Janus code, original hosts/configuration, private launcher and profiles, raw receipts, agent transcripts, credentials, and model weights are not distributed.

## Setup, verify and tear down

Use a disposable Linux environment with Python 3.14.7 and a POSIX shell (tested). No third-party Python packages, GitHub credential, cloud account, Docker, or model are required for the reference run. After release, clone the public repository (or unpack a release archive and begin with the checksum command):

    git clone https://github.com/Vezryn-LLC/janus-openclaw-demo.git
    cd janus-openclaw-demo
    sha256sum -c SHA256SUMS
    ./verify-reference.sh

The script creates a temporary directory and an ephemeral loopback listener, verifies seven lifecycle assertions, confirms the meeting-room exercise's one expected failure, applies the one-line correction to the temporary copy, runs all four passing tests and validates the policy shape. Temporary state and the listener close automatically. To run the lifecycle alone:

    python3 reference/canary.py

## Related OpenClaw work

These are external contribution links, not steps to reproduce issues, and they are not prerequisites for the demo.

- [SQLite FTS5 startup report](https://github.com/openclaw/openclaw/issues/225697)
- [Scoped missing-auth-profile invariant report](https://github.com/openclaw/openclaw/issues/226056)
- [Agent database temporary-directory diagnostics](https://github.com/openclaw/openclaw/pull/225887)

The [MIT license](LICENSE) applies only to the Vezryn-authored artifacts in this package. It does not license Janus or any third-party software, services, model weights, names or assets.
