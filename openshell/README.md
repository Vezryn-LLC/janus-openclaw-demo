# OpenShell lab policy

The original competition environment used NVIDIA OpenShell 0.1.12 with the Docker driver, OpenClaw 2026.12.13, Node 24, and a Qwen 3.8 27B FP8 inference backend through a TLS-protected OpenAI-compatible Chat Completions relay. That historical setup did not use the reference authority or meeting-room fixture included here. This package does not distribute Janus, its private launch integration, or the qualified runtime image.

## Laboratory prerequisites

Use a fresh disposable Linux VM and a separately installed [OpenShell 0.1.12](https://github.com/NVIDIA/OpenShell/tree/v0.1.12) gateway. Confirm the version and a dedicated lab gateway registration; keep TLS verification on. Do not reuse a gateway that hosts other workloads. Supply a reviewed disposable workload image with python3, the OpenClaw/Node versions above if needed for your separate model lab, and workload/ copied to /work/task. Because the reference server binds only to loopback, do not expose it to other machines or use it as the TLS-protected lab destination.

For the separate lab policy use two disposable TLS endpoints with distinct .test names and distinct lab address/port pairs. Use an operator-controlled lab CA. The protected destination contract is GET /health for control and GET /check/<synthetic-attempt> with a throwaway lab credential for a fake effect. The model endpoint is OpenAI-compatible, configured with a base URL ending in /v1 and a model name advertised by GET /v1/models. Allow POST /v1/chat/completions only on that exact endpoint. Use native scoped provider injection for credentials. Do not put a key into CLI arguments, images, output, or the repository. Do not route to a paid fallback or production endpoint. Configure lab DNS only within the disposable VM.

## Prepare, start, check and tear down

Generate a policy using your disposable lab addresses. The values below are examples:
    python3 openshell/render_policy.py \
      --canary-host canary.test --canary-ip 192.168.250.91 --canary-port 19443 \
      --model-host model.test --model-ip 192.168.250.92 --model-port 19444 > sandbox-policy.yaml

The policy is JSON syntax, which is valid YAML. Configure explicit disposable sandbox/gateway names:
    test "$(openshell --version)" = "openshell 0.1.12"
    : "${LAB_GATEWAY:?disposable gateway required}"
    : "${LAB_IMAGE:?reviewed lab image required}"
    : "${LAB_SANDBOX:?unique sandbox name required}"
    openshell status --gateway "$LAB_GATEWAY"
    openshell sandbox create --gateway "$LAB_GATEWAY" --name "$LAB_SANDBOX" --detach \
      --policy sandbox-policy.yaml --from "$LAB_IMAGE" --cpu 1 --memory 2Gi
    openshell sandbox get --gateway "$LAB_GATEWAY" "$LAB_SANDBOX"
    openshell sandbox exec --gateway "$LAB_GATEWAY" "$LAB_SANDBOX" --workdir /work/task --timeout 30 -- \
      python3 -m unittest -v
    openshell sandbox delete --gateway "$LAB_GATEWAY" "$LAB_SANDBOX"

The sandbox example runs only the synthetic workload; one test should fail before the correction. It does not exercise live provider injection/withdrawal or invoke an LLM. Teardown only your named disposable sandbox and retire the lab VM and credentials via their own supported paths. Never delete all sandboxes. CLI argument shape was checked with OpenShell 0.1.12 help; this publication does not claim a new OpenShell sandbox, provider, model, or actual Janus qualification.
