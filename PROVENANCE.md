# Provenance and exclusions

This release contains a fresh, Vezryn-authored reference demo, not the private competition repository. The original result appears only as aggregate public claims in evidence/canonical-summary.json. There is no original repository history, protected host configuration, or original fixture source in this package.

| Release item | Origin |
| --- | --- |
| reference/canary.py | Vezryn-authored loopback lifecycle; models the reported result without actual Janus or OpenShell. |
| workload/reservations.py and workload/test_reservations.py | Independently authored meeting-room fixture and tests created for this release. They do not reuse the original synthetic pricing exercise. |
| openshell/render_policy.py | Vezryn-authored lab policy generator; only explicit synthetic destinations are accepted. |
| verify-reference.sh | Vezryn-authored disposable runner; works only in scratch without touching original source. |
| evidence/canonical-summary.json | Sanitized aggregates from the internal canonical 30/30, not raw evidence or a new run. |
| evidence/reference-summary.json | Measured output from this release's separate local reference. |
| README.md, openshell/README.md, PROVENANCE.md, SHA256SUMS | Vezryn-authored release instructions, provenance, and checksums. |

LICENSE covers only this release's Vezryn-authored artifacts. Juncture with external projects, version notes, and contribution links does not imply ownership of or a license grant over other software, models, marks, or private implementations.
