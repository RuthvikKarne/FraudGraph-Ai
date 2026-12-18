# Environment inspection

Observed 2026-12-18 in PowerShell on Windows, repository initially README-only, main tracking origin/main at RuthvikKarne/FraudGraph-Ai.

| Check | Observation |
| --- | --- |
| Python | 3.11.0 |
| Node | v26.13.0 |
| npm | 11.20.0 |
| Git | Installed, repository accessible |
| GitHub CLI | Not available in prior repository setup; connector supports reads and existing-repo writes |
| Docker CLI | 29.9.3 |
| Docker engine | Unavailable; Linux engine named pipe missing |
| NVIDIA | GeForce GT 710, 2048 MiB reported by nvidia-smi |
| CPU / RAM | CIM query denied in sandbox; capacity not yet verified |
| Disk | Initial PowerShell drive output did not provide a usable capacity figure |
| Network | Sandbox DNS failed; approved public GitHub read succeeded; unauthenticated API rate limit later reached; connector used for remaining records |
| Skills | Host supports SKILL.md skills including skill-installer, document tools and computer use; no external frontend/ML skill installed in this phase |

Use CPU-only experiments provisionally; nvidia-smi availability does not establish compatible PyTorch/CUDA support. RAM/disk profiling and modern GPU access remain feasibility checks before large runs. No runtime upgrades or Docker startup changes made.
