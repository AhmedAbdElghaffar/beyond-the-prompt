# Track 11 — Cloud, DevOps & Deployment Engineering

> **Fast-Track map (added 2026-12-20; see `book/`):**
> - **Roles (see `book/Appendix-A-Role-Guide.md`):** SYS O · FDE U · AIE U · PO –
> - **Must (book week 6, chapter 8):** Section 5 Module 1 Linux (5.5 permissions, 5.6 users/sudo, 5.10 systemd, 5.11 logs, 5.12 SSH); Section 6 Module 2 (6.7 TLS, 6.9-6.10 reverse proxy, 6.12 troubleshooting ladder); Section 7 Module 3 (7.7 Dockerfile, 7.9 volumes, 7.12 Compose, 7.14 image security); Section 9 Module 5 (9.3 pipeline flow, 9.6 CI example, 9.7-9.8 releases and rollback); Section 12 Module 8 (12.5 secrets).
> - **Should:** Section 11 Module 7 (11.2 three pillars, 11.6 SLOs, 11.9 backup/DR); Section 13 Module 9 (13.4 Open WebUI compose, 13.11 classification-aware routing); Section 15 Troubleshooting Playbook (15.4 runbook template); Section 17.5 post-mortem template; Section 14 Projects 4, 5, 6, 9.
> - **Later (long-term depth):** Section 8 Module 4 Cloud; Section 9.11 Terraform; Section 10 Module 6 Kubernetes; Section 6.3-6.4 subnetting/TCP depth; Section 14 Projects 7, 8, 10; Section 19 analogy map (read once, useful).

## Master Reference (Self-Contained Study Guide + Lab Manual)

> **Audience:** engineers following the AI roles program · **Program:** AI Systems Engineering & Forward Deployed Engineering (12 tracks)
> **Purpose:** One file that holds the whole Track 11 plan: scope, boundaries, dependencies, diagrams, mechanics, annotated code, libraries/tools, labs, troubleshooting drills, assessments, and resume templates.
> **Rule of use:** If a chat session dies, paste the *Resume Prompt* (Section 17) plus this file's relevant section into a new chat and continue.

### Verification status (read this first)
- Concepts, protocols, commands and file formats here are stable engineering fundamentals.
- **Product versions, image tags, action versions, provider versions, pricing, licences and Open WebUI / Hermes specifics were NOT verified against live documentation while writing this file.** Every such item is marked `⚠ VERIFY`. Before using one in a real deployment, check the official docs listed in Section 16.
- If your platform uses an agent runtime such as **Hermes**, establish its exact version before any version-specific recommendation. Nothing here assumes a Hermes version.
- Code samples are **educational prototypes**, not production-hardened. Section 0.3 explains the three maturity labels used.

---

## Table of Contents
0. How to use this file
1. Where Track 11 sits in the whole program
2. Track boundaries and handoffs
3. Learning path (sequence and dependencies)
4. Lab environment setup
5. Module 1 — Linux foundations and administration
6. Module 2 — Computer networking
7. Module 3 — Containerization
8. Module 4 — Cloud computing
9. Module 5 — Deployment engineering and CI/CD
10. Module 6 — Orchestration and distributed systems
11. Module 7 — Observability and reliability
12. Module 8 — Security and enterprise operations
13. Module 9 — AI infrastructure deployment
14. Practical projects 1–10 (specs and acceptance criteria)
15. Troubleshooting playbook and drills
16. Official documentation sources and libraries/tools index
17. Progress tracker, assessment bank, resume prompt, handoff templates
18. Glossary and cheat sheets
19. Embedded/automotive analogy map

---

## 0. How to use this file

### 0.1 Reading modes
| Mode | When | What to read |
|---|---|---|
| Survey | First pass, 1 hour | Sections 1–3, then skim headings of 5–13 |
| Study | Per module | Module section top to bottom, run every lab command |
| Drill | Before moving on | The module's "Troubleshooting drills" and "Checkpoint" |
| Reference | During real work | Section 15, 18, cheat sheets |
| Handoff | End of session | Section 17 templates |

### 0.2 The per-subject teaching loop (applies to every module)
```mermaid
flowchart LR
    A["1 Problem it solves"] --> B["2 Fundamental concepts"]
    B --> C["3 Underlying architecture"]
    C --> D["4 Execution and communication flow"]
    D --> E["5 Small practical example"]
    E --> F["6 Operational considerations"]
    F --> G["7 Security implications"]
    G --> H["8 Alternatives and trade-offs"]
    H --> I["9 Troubleshooting + decision assessment"]
    I -->|"gaps found"| B
    I -->|"passed"| J["Next subject"]
```

### 0.3 Maturity labels used in code
- **[EDU]** Simplified educational example. Shows the mechanism, skips hardening.
- **[PROTO]** Practical prototype. Runs for a demo or internal test.
- **[PROD]** Production-grade pattern. Still must be validated against your environment and current docs.

Unlabeled snippets are [EDU].

### 0.4 Interaction rules in the chat (from the project instructions)
- One major subject at a time; no dumping the whole track.
- Starting depth is assessed first. One question at a time.
- No advancing while a significant misunderstanding remains.
- Kubernetes is not introduced until containers and the problem orchestration solves are understood.
- Troubleshooting exercises are mandatory, not optional.

---

## 1. Where Track 11 sits in the whole program

### 1.1 The twelve tracks
```mermaid
flowchart TB
    subgraph F["AI Foundations"]
        T1["T1 AI, ML and LLM Fundamentals"]
        T2["T2 LLM Engineering and Deployment"]
    end
    subgraph A["AI Application Engineering"]
        T3["T3 AI Agent Engineering"]
        T4["T4 Hermes and Open WebUI Engineering"]
        T5["T5 Advanced RAG and Enterprise Knowledge"]
        T6["T6 Fine-Tuning and Evaluation"]
    end
    subgraph S["AI Systems Engineering"]
        T7["T7 Production AI and Enterprise Architecture"]
        T8["T8 AI Harness and Desktop App"]
        T9["T9 Local AI Platform and Infrastructure"]
    end
    subgraph FDEF["FDE Foundations"]
        T10["T10 Software Engineering and Enterprise Integration"]
        T11["T11 Cloud, DevOps and Deployment  (THIS FILE)"]
    end
    subgraph FDED["FDE Delivery"]
        T12["T12 Forward Deployed Engineering and Solution Delivery"]
    end
    T1 --> T2 --> T9
    T2 --> T3 --> T4
    T3 --> T5
    T2 --> T6
    T4 --> T7
    T5 --> T7
    T7 --> T8
    T7 --> T9
    T10 --> T11 --> T12
    T11 -.->|"infra under"| T4
    T11 -.->|"infra under"| T9
    T11 -.->|"deployment basis"| T7
    T11 -.->|"deployment basis"| T8
    T10 -.->|"apps to deploy"| T11
    T11 ==> T12
    style T11 fill:#ffd966,stroke:#b8860b,stroke-width:3px
```

### 1.2 Track 11 against the five-layer reference architecture
Track 11 is mostly **horizontal**: it is the substrate and operations discipline under every layer.

```mermaid
flowchart TB
    L1["Layer 1 Employee Interface: Open WebUI, desktop app, IDE integrations"]
    L2["Layer 2 API Gateway and Identity: auth, SSO, RBAC, rate limit, audit"]
    L3["Layer 3 AI Orchestration: Hermes, agent runtimes, MCP, tools, memory, RAG"]
    L4["Layer 4 Model Serving: hosted APIs, open-weight models, inference engines"]
    L5["Layer 5 Enterprise Data: docs, code, DBs, Git, Jira, Confluence"]
    SUB["TRACK 11 SUBSTRATE: Linux, networking, containers, cloud, CI/CD, orchestration, observability, security"]
    L1 --> L2 --> L3 --> L4
    L3 --> L5
    SUB -.-> L1
    SUB -.-> L2
    SUB -.-> L3
    SUB -.-> L4
    SUB -.-> L5
```

| Technology | Layer | Problem solved | Essential? | Communicates with |
|---|---|---|---|---|
| Linux + systemd | all | Runtime OS, process supervision | Essential | everything |
| TCP/IP, DNS, TLS | all | Reachability and encryption | Essential | everything |
| Reverse proxy (Nginx/Caddy/Traefik) | 2 | Single entry point, TLS termination, routing | Essential in practice | UI, APIs |
| Docker/OCI containers | 1–5 | Reproducible packaging and isolation | Essential | registry, runtime |
| Docker Compose | 1–5 | Multi-container single-host stacks | Essential for small deployments | Docker Engine |
| Kubernetes | 1–5 | Multi-node scheduling, self-healing, scaling | Optional until scale or multi-node requires it | container runtime, CNI, CSI |
| CI/CD | build/release | Repeatable tested releases | Essential | Git, registry, target env |
| Terraform | cloud | Declarative infrastructure | Strongly recommended | cloud APIs |
| Prometheus/Grafana/Loki/OTel | ops | Visibility into health and performance | Essential for production | all services |
| Vault / cloud secret manager | 2–5 | Secret storage and rotation | Essential for production | apps, CI |
| NVIDIA Container Toolkit | 4 | GPU access from containers | Essential only with NVIDIA GPUs | Docker/K8s, drivers |

### 1.3 Cross-references (what Track 11 gives to and takes from other tracks)
| Other track | Takes from Track 11 | Gives to Track 11 |
|---|---|---|
| T1 Fundamentals | nothing | vocabulary: what an "inference workload" is |
| T2 LLM Engineering/Deployment | process and container basics to run inference | what a model server exposes (OpenAI-style HTTP API, ports, memory profile) |
| T3 Agents | sandboxing, resource limits, secrets handling | agent runtime needs: long-running processes, tool permissions |
| T4 Hermes + Open WebUI | how to deploy, persist, and proxy them | actual config surface (⚠ must be established per version) |
| T5 RAG | DB/vector store deployment, backup, persistence | data volume and access patterns |
| T6 Fine-tuning | batch/GPU job scheduling, storage | training job requirements |
| T7 Production AI architecture | environments, SLOs, audit, DR | governance requirements to design for |
| T8 Desktop harness | update channels, signing, release pipelines, secure remote access | client-to-server protocol needs |
| T9 Local AI platform | everything operational: networking, containers, monitoring | GPU/inference specifics (kept out of this track) |
| T10 SE + integration | CI/CD, container build of apps | the apps to deploy (FastAPI, PostgreSQL, React) |
| T12 FDE delivery | customer-environment assessment, secure architecture, handover runbooks | customer scenarios used as exam cases |

---

## 2. Track boundaries and handoffs

| Topic | Track 11 does | Another track does |
|---|---|---|
| Model serving | Deploy the container, expose the port, monitor, secure | **T2/T9**: engine internals, quantization, batching, KV cache, GPU memory math |
| GPU | Make the GPU visible in a container/pod, monitor utilization | **T9**: hardware selection, CUDA, inference optimization |
| Architecture | Deployment architecture, network segmentation | **T7**: governance, AI architecture decisions |
| Application code | Package, ship, run it | **T10**: write it |
| Customer engagement | Assess the environment technically | **T12**: discovery, scoping, communication |

**Rule:** if a topic goes into "how the model computes faster," stop and defer to T9. If it goes into "how the process starts, listens, restarts, is secured, is observed," it is T11.

---

## 3. Learning path (sequence and dependencies)

### 3.1 Module dependency graph
```mermaid
flowchart LR
    M1["M1 Linux"] --> M2["M2 Networking"]
    M1 --> M3["M3 Containers"]
    M2 --> M3
    M3 --> M5["M5 CI/CD and IaC"]
    M2 --> M4["M4 Cloud"]
    M1 --> M4
    M4 --> M5
    M3 --> M6["M6 Kubernetes"]
    M2 --> M6
    M5 --> M6
    M6 --> M7["M7 Observability"]
    M3 --> M7
    M1 --> M8["M8 Security"]
    M2 --> M8
    M3 --> M8
    M4 --> M8
    M7 --> M9["M9 AI infrastructure"]
    M8 --> M9
    M6 --> M9
    M3 --> M9
```

### 3.2 Recommended order and gating
Order: **M1 → M2 → M3 → M4 (concepts) → M5 → M6 → M7 → M8 → M9**. Security (M8) concepts are introduced *inline* from M1 onward (permissions, SSH keys, TLS, non-root containers) and consolidated in M8.

| Gate | Condition to pass | Evidence |
|---|---|---|
| G1 after M1 | Diagnose a dead service on Linux from logs and `systemctl` | Drill 1.A–1.D solved |
| G2 after M2 | Explain a failing `curl` to a domain layer by layer | Drill 2.A–2.D solved |
| G3 after M3 | Containerize an app, run multi-container Compose, debug a crash-looping container | Projects 3–4 |
| G4 after M5 | CI builds, tests, pushes image, deploys, rolls back | Project 6 |
| G5 before M6 | Can articulate what Compose cannot do that Kubernetes does | oral answer |
| G6 after M7 | Alert fires on a real fault you inject | Project 8 |
| G7 after M9 | Deploy full AI stack and write threat/ops notes | Projects 9–10 |

### 3.3 Pace suggestion (adjust freely)
Pace is your choice. A workable cadence is one module per few focused sessions, with a lab and a drill each time. Modules 1–3 are the longest and most valuable; do not rush them.

---

## 4. Lab environment setup

### 4.1 Options
| Option | Pros | Cons | Use for |
|---|---|---|---|
| Linux VM (VirtualBox/VMware/Hyper-V) with Ubuntu Server LTS ⚠ VERIFY current LTS | Closest to a real server, full systemd, can break it safely | Uses RAM/disk | M1, M2, M3, M5, M8 |
| WSL2 (Windows) | Fast start, good for tooling | systemd/networking differ from real servers | M3 build practice, scripting |
| Cheap cloud VM | Real public IP, DNS, TLS exercises | Cost, must secure from day 1 | M2 TLS, M4 |
| Local Kubernetes (kind, minikube, k3d) | No cloud cost | Single-machine caveats | M6 |
| Spare PC or mini-server | Real hardware, can test GPU later | Hardware needed | M9 |

**Recommended baseline:** one Ubuntu Server LTS VM with 2+ vCPU, 4+ GB RAM, 30+ GB disk, bridged or NAT with port forwarding, SSH access from your host.

### 4.2 Tools to install on the lab host (names; versions ⚠ VERIFY)
```bash
# Core CLI tools
sudo apt update
sudo apt install -y curl wget git vim jq tmux htop net-tools dnsutils \
  iproute2 iputils-ping traceroute tcpdump nmap openssl ca-certificates \
  unzip lsof strace sysstat

# Python tooling (for the sample API)
sudo apt install -y python3 python3-venv python3-pip

# Docker Engine + Compose plugin: follow the OFFICIAL install page (docs.docker.com).
# Do not use random install scripts on production machines.
```

### 4.3 Course repository layout (create once, reuse for all projects)
```text
track11-lab/
├── README.md
├── app/                     # Project 2: Python API
│   ├── main.py
│   ├── requirements.txt
│   └── tests/test_main.py
├── docker/                  # Project 3-4
│   ├── Dockerfile
│   └── compose.yaml
├── proxy/                   # Project 5
│   └── nginx.conf
├── .github/workflows/       # Project 6
│   └── ci.yml
├── infra/terraform/         # Project 7
│   └── main.tf
├── k8s/                     # Module 6
│   ├── deployment.yaml
│   ├── service.yaml
│   └── ingress.yaml
├── observability/           # Project 8
│   ├── prometheus.yml
│   └── alert-rules.yml
├── ai-stack/                # Project 9
│   └── compose.yaml
└── runbooks/                # Project 10 + incident notes
```

---

## 5. Module 1 — Linux Foundations and Administration

### 5.1 Why it exists
Every server, container, Kubernetes node, cloud VM and GPU box you will touch runs Linux. A "container" is a Linux process with extra isolation. Weak Linux skills make later modules guesswork.

### 5.2 Prerequisites
Basic command-line comfort. You already know C/C++, processes, scheduling and debugging from embedded work.

### 5.3 Kernel space versus user space
```mermaid
flowchart TB
    subgraph US["User space"]
        APP["Applications: python, nginx, bash"]
        LIB["Libraries: glibc"]
    end
    SYS["System call interface: read, write, open, fork, execve, mmap, socket"]
    subgraph KS["Kernel space"]
        SCHED["Scheduler"]
        MM["Memory manager"]
        VFS["VFS and filesystems"]
        NET["Network stack"]
        DRV["Device drivers"]
    end
    HW["Hardware: CPU, RAM, disk, NIC, GPU"]
    APP --> LIB --> SYS --> KS --> HW
```
**Key idea:** user programs never touch hardware directly; they ask the kernel through system calls. `strace` shows these calls. Embedded analogy: user space ≈ application SWCs, kernel ≈ privileged OS/MCAL, syscalls ≈ OS service calls.

### 5.4 Processes and threads
- **Process:** isolated address space, own file descriptor table, PID. Created by `fork()` + `execve()`.
- **Thread:** shares address space with its process, own stack and registers.
- **States:** running, sleeping (interruptible/uninterruptible `D`), stopped, zombie `Z`.
- **Signals:** `SIGTERM` (15, polite stop), `SIGKILL` (9, cannot be caught), `SIGHUP` (1, often reload), `SIGINT` (2, Ctrl-C).

```mermaid
sequenceDiagram
    participant Sh as bash (parent)
    participant K as Kernel
    participant Ch as new process
    Sh->>K: fork()
    K-->>Sh: child PID
    K-->>Ch: copy of parent (return 0)
    Ch->>K: execve("/usr/bin/python3", args)
    K-->>Ch: replace memory image with python
    Ch->>K: exit(code)
    K-->>Sh: SIGCHLD, parent reads exit status via wait()
```
**Zombie** = child exited but parent has not `wait()`ed. Relevant later: PID 1 inside containers must reap children (use `--init` or a proper init).

### 5.5 Filesystems and permissions
Hierarchy (FHS): `/etc` config, `/var/log` logs, `/var/lib` state, `/opt` third-party software, `/usr/bin` binaries, `/home` users, `/tmp` temp, `/proc` and `/sys` kernel views, `/dev` devices.

Permission model (user, group, other × read, write, execute):
```text
-rwxr-x---  1 appuser appgrp  4096 Dec  8 10:00 run.sh
 │└┬┘└┬┘└┬┘
 │ │  │  └─ other: no access
 │ │  └──── group: r-x (5)
 │ └─────── owner: rwx (7)
 └───────── file type (- file, d directory, l symlink)
numeric: 750
```
```bash
chmod 750 run.sh              # owner rwx, group r-x, others none
chown appuser:appgrp run.sh   # change owner and group
chmod u+x script.sh           # symbolic form: add execute for owner
umask                         # default permission mask for new files
ls -l; stat file              # inspect permissions and metadata
# Special bits: setuid (4xxx), setgid (2xxx), sticky (1xxx, e.g. /tmp)
find / -perm -4000 -type f 2>/dev/null   # audit setuid binaries
```
Directory `x` = permission to enter/traverse; `r` = list names; `w` = create/delete entries.

### 5.6 Users, groups, sudo
```bash
id                                # uid, gid, groups
sudo adduser deploy               # create a normal user
sudo usermod -aG docker deploy    # add to group (docker group is effectively root, see M8)
sudo visudo                       # edit sudoers safely
getent passwd deploy              # user database lookup
# Principle: daily work as normal user; sudo only for the command that needs it.
# Service accounts: create a dedicated no-login system user per service.
sudo useradd --system --no-create-home --shell /usr/sbin/nologin myapi
```

### 5.7 Shell and core tools
```bash
# Navigation and files
pwd; ls -la; cd /var/log; cp -r src dst; mv a b; rm -r dir   # rm is permanent. Check before running.
# Viewing and searching
less file; head -n 20 file; tail -n 100 file; tail -f file
grep -rn "ERROR" /var/log/myapi/        # recursive search with line numbers
grep -E "timeout|refused" app.log       # extended regex
find /etc -name "*.conf" -mtime -1      # modified in the last day
# Pipes and redirection: build small tools from small commands
cat access.log | awk '{print $9}' | sort | uniq -c | sort -rn | head   # status code histogram
command > out.txt 2> err.txt            # stdout and stderr separately
command > all.txt 2>&1                  # both to one file
# Text processing
sed -i 's/old/new/g' file               # in-place replace
awk -F: '{print $1,$3}' /etc/passwd     # fields
jq '.data[] | .id' response.json        # JSON in the shell
```

### 5.7.1 Bash scripting (with commented concepts)
```bash
#!/usr/bin/env bash
# [EDU] health-check script demonstrating robust bash habits
set -euo pipefail            # -e exit on error, -u error on unset var, -o pipefail catch pipe failures
IFS=$'\n\t'                  # safer word splitting

URL="${1:-http://127.0.0.1:8000/healthz}"   # first arg or default
MAX_TRIES=5

log() { printf '%s %s\n' "$(date -Is)" "$*"; }   # function with timestamp

for ((i=1; i<=MAX_TRIES; i++)); do
  # -f fail on HTTP>=400, -s silent, -S show errors, --max-time prevents hanging forever
  if curl -fsS --max-time 3 "$URL" >/dev/null; then
    log "healthy on try $i"
    exit 0
  fi
  log "try $i failed, sleeping"
  sleep $((i * 2))           # linear backoff
done

log "service unhealthy after $MAX_TRIES tries"
exit 1                       # non-zero exit code lets CI/systemd/cron detect failure
```
Concepts shown: strict mode, parameter default, functions, loops, exit codes, timeouts, backoff. Quote every variable expansion (`"$var"`).

### 5.8 Environment variables
```bash
export API_KEY=abc            # visible to child processes of this shell
env | sort                    # list environment
printenv HOME
# Persistence: ~/.bashrc (interactive shells), /etc/environment, systemd Environment=/EnvironmentFile=
# SECURITY: secrets in env vars are visible in /proc/<pid>/environ to same user/root. Prefer secret files with 600 perms or a secret manager.
```
Twelve-factor idea: configuration comes from the environment, not baked into code or images.

### 5.9 Package management (Debian/Ubuntu focus)
```bash
sudo apt update                    # refresh package index
sudo apt install nginx             # install
apt-cache policy nginx             # which version and from which repo
dpkg -L nginx                      # files installed by a package
dpkg -S /usr/sbin/nginx            # which package owns a file
sudo apt remove --purge nginx      # remove including config
# Third-party repos need a signed key. Understand the trust you add. (supply-chain risk, M8)
# RHEL family equivalent: dnf/yum, rpm.
```

### 5.10 Services and systemd
systemd is PID 1 on most distros. It starts services in dependency order, supervises, restarts, logs to the journal.

```mermaid
flowchart LR
    BOOT["Kernel boots"] --> INIT["systemd PID 1"]
    INIT --> TARGET["default.target (multi-user)"]
    TARGET --> NET["network-online.target"]
    NET --> SVC["myapi.service"]
    SVC -->|"Restart=on-failure"| SVC
    SVC --> JRN["journald logs"]
```
```ini
# /etc/systemd/system/myapi.service   [PROTO]
[Unit]
Description=My Python API
After=network-online.target          # ordering: start after the network is up
Wants=network-online.target          # soft dependency

[Service]
Type=simple
User=myapi                           # least privilege: dedicated non-root user
Group=myapi
WorkingDirectory=/opt/myapi
EnvironmentFile=/etc/myapi/env       # chmod 640 root:myapi. Secrets live here, not in the unit file.
ExecStart=/opt/myapi/venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000
Restart=on-failure                   # supervise: restart if it exits non-zero
RestartSec=3
# Hardening options (each reduces blast radius; verify with systemd-analyze security):
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
ReadWritePaths=/var/lib/myapi

[Install]
WantedBy=multi-user.target           # enable at boot
```
```bash
sudo systemctl daemon-reload            # re-read unit files
sudo systemctl enable --now myapi       # start now and at boot
systemctl status myapi                  # state, last log lines, PID, cgroup
sudo systemctl restart myapi
journalctl -u myapi -f                  # follow logs
journalctl -u myapi --since "10 min ago" -p err
systemctl list-units --failed
systemd-analyze security myapi          # hardening score
```
Embedded analogy: systemd ≈ EcuM/BswM startup sequencing plus a supervisor like WdgM for restarts.

### 5.11 Logs and troubleshooting method
Log locations: `journalctl` (systemd services), `/var/log/syslog` or `/var/log/messages`, `/var/log/auth.log` (SSH and sudo), `dmesg` (kernel ring buffer, OOM kills, disk errors), app-specific under `/var/log/<app>/`.

**Systematic triage ("USE" + layers):**
```mermaid
flowchart TD
    S["Symptom: service not responding"] --> A{"Is the process running?"}
    A -->|"no"| A1["systemctl status, journalctl -u: crash reason, exit code, OOM?"]
    A -->|"yes"| B{"Is it listening on the expected port?"}
    B -->|"no"| B1["ss -tlnp: wrong bind address or port, config error"]
    B -->|"yes"| C{"Reachable locally? curl 127.0.0.1"}
    C -->|"no"| C1["App hung, deadlock, wrong path, dependency down"]
    C -->|"yes"| D{"Reachable from another host?"}
    D -->|"no"| D1["Bind 127.0.0.1 only? Firewall? Security group? Routing?"]
    D -->|"yes"| E{"Slow rather than down?"}
    E -->|"yes"| E1["CPU, memory, disk IO, network, DB latency (resource section)"]
    E -->|"no"| E2["Check proxy, DNS, TLS, client config"]
```
```bash
ps aux --sort=-%mem | head           # who uses memory
ss -tlnp                             # listening TCP sockets with owning process
lsof -i :8000                        # who holds the port
dmesg -T | grep -i -E "oom|killed"   # out-of-memory killer evidence
df -h; df -i                         # disk space AND inode exhaustion
du -sh /var/* 2>/dev/null | sort -h | tail
```

### 5.12 SSH and remote administration
```mermaid
sequenceDiagram
    participant C as Client
    participant S as sshd (server)
    C->>S: TCP connect port 22
    S-->>C: server host key + version
    C->>C: check ~/.ssh/known_hosts (detect MITM)
    C->>S: key exchange (session keys derived)
    Note over C,S: channel now encrypted
    C->>S: public key auth: signed challenge
    S->>S: verify against ~/.ssh/authorized_keys
    S-->>C: authenticated, open shell
```
```bash
ssh-keygen -t ed25519 -C "lab-user"            # generate keypair; protect private key with a passphrase
ssh-copy-id deploy@server                        # install public key into authorized_keys
ssh -J bastion deploy@internal-host              # jump host
ssh -L 8080:localhost:80 deploy@server           # local port forward (tunnel)
scp file deploy@server:/tmp/ ; rsync -avz dir/ deploy@server:/opt/dir/
```
```text
# /etc/ssh/sshd_config hardening [PROD pattern]
PasswordAuthentication no
PermitRootLogin no
PubkeyAuthentication yes
AllowUsers deploy
# After editing: sudo sshd -t   (syntax check), then sudo systemctl reload ssh
# Keep a second session open while changing SSH config to avoid locking yourself out.
```
Also learn: `~/.ssh/config` host aliases, `fail2ban`/rate limiting, SSH certificates for fleets (concept).

### 5.13 Resource monitoring
```bash
top / htop                  # CPU, memory, load per process
uptime                      # load averages (1, 5, 15 min). Compare to CPU count.
free -h                     # memory; "available" is what matters, not "free"
vmstat 1 5                  # run queue, swap, IO, CPU
iostat -xz 1                # disk utilization and latency (sysstat)
pidstat 1                   # per-process stats
```
Interpretation habits: high load + low CPU often means IO wait; swapping (`si/so` > 0 in vmstat) signals memory pressure; `D` state processes suggest storage or NFS problems.

### 5.14 Module 1 troubleshooting drills
- **1.A** Service fails at boot: unit has `ExecStart` pointing at a path that does not exist. Find it from `systemctl status` and `journalctl`.
- **1.B** API works under `curl 127.0.0.1` but not from outside. Cause: bound to loopback. Fix bind address *and* think about whether you should expose it directly.
- **1.C** Disk is "full" but `du` shows little. Check `df -i` (inodes) and deleted-but-open files (`lsof +L1`).
- **1.D** Process vanishes randomly. Find OOM kill in `dmesg`, adjust memory use or limits.
- **1.E** SSH key login rejected. Check permissions: `~/.ssh` 700, `authorized_keys` 600, home not group-writable.

### 5.15 Checkpoint (self-test)
1. Difference between a process and a thread; what does `fork()+execve()` do?
2. What does `chmod 640` mean in words? Why would a directory need `x`?
3. Why is a secret in an environment variable less safe than people think?
4. What is the difference between `systemctl enable` and `start`?
5. A service is `active (running)` but returns nothing. List your next three checks.

---

## 6. Module 2 — Computer Networking

### 6.1 Why it exists
Every deployment failure eventually becomes "who can reach what, on which port, with which name, over what trust." Your CAN/Ethernet background (ComStack, DoIP in diagnostics) transfers: layers, addressing, framing, timing.

### 6.2 Layered models
```mermaid
flowchart TB
    subgraph OSI["Practical (TCP/IP) view"]
        L7["Application: HTTP, DNS, SSH, gRPC"]
        L6["Security: TLS (between app and transport)"]
        L4["Transport: TCP, UDP (ports)"]
        L3["Internet: IP, ICMP (addresses, routing)"]
        L2["Link: Ethernet, Wi-Fi (MAC, frames)"]
        L1["Physical: cable, radio"]
    end
    L7 --> L6 --> L4 --> L3 --> L2 --> L1
```
Encapsulation: data → TCP segment (src/dst port) → IP packet (src/dst IP) → Ethernet frame (src/dst MAC). Embedded analogy: signal → PDU → I-PDU → L-PDU through PduR/CanIf.

### 6.3 IP addressing and subnetting
- IPv4: 32 bits. CIDR `a.b.c.d/n`: first `n` bits are the network part.
- Private ranges (RFC 1918): `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`.
- Loopback `127.0.0.0/8`. Link-local `169.254.0.0/16`.

Worked examples:
```text
192.168.1.0/24  -> mask 255.255.255.0   -> 256 addresses, 254 usable hosts (.1-.254)
10.0.0.0/16     -> 65,536 addresses
192.168.1.0/26  -> 64 addresses, 62 usable. Subnets: .0, .64, .128, .192
Hosts usable = 2^(32-n) - 2 (network and broadcast addresses reserved, in classic subnets)
Is 192.168.1.130 in 192.168.1.128/26?  .128-.191 -> yes.
```
```bash
ip addr                    # interfaces and IPs
ip route                   # routing table (default gateway)
ip neigh                   # ARP/neighbor cache (IP to MAC)
ipcalc 192.168.1.0/26      # (if installed) subnet math
```
Cloud tie-in: VPC/VNet design is subnet planning. Avoid overlapping CIDRs between sites you may later connect by VPN.

### 6.4 TCP and UDP
```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: SYN (seq=x)
    S-->>C: SYN-ACK (seq=y, ack=x+1)
    C->>S: ACK (ack=y+1)
    Note over C,S: connection established
    C->>S: data
    S-->>C: ACK
    C->>S: FIN
    S-->>C: ACK, FIN
    C->>S: ACK
```
| | TCP | UDP |
|---|---|---|
| Delivery | reliable, ordered, retransmits | best-effort, no ordering |
| Overhead | handshake, state, congestion control | minimal |
| Typical use | HTTP/1.1, HTTP/2, SSH, DB | DNS queries, QUIC/HTTP/3 transport, streaming, telemetry |

Socket = (protocol, local IP, local port, remote IP, remote port). A server `bind()`s and `listen()`s; a client `connect()`s from an ephemeral port.
Connection states to recognize: `LISTEN`, `ESTABLISHED`, `TIME_WAIT`, `CLOSE_WAIT` (many CLOSE_WAIT often means the app forgot to close sockets).

### 6.5 DNS
```mermaid
sequenceDiagram
    participant App as Client app
    participant Stub as Stub resolver (OS)
    participant Rec as Recursive resolver
    participant Root as Root servers
    participant TLD as .com TLD servers
    participant Auth as Authoritative server
    App->>Stub: resolve api.example.com
    Stub->>Rec: query (cache miss)
    Rec->>Root: who handles .com?
    Root-->>Rec: TLD NS
    Rec->>TLD: who handles example.com?
    TLD-->>Rec: authoritative NS
    Rec->>Auth: A record for api.example.com?
    Auth-->>Rec: 203.0.113.10 (TTL 300)
    Rec-->>Stub: answer, cached for TTL
    Stub-->>App: 203.0.113.10
```
Record types: `A` (IPv4), `AAAA` (IPv6), `CNAME` (alias), `MX`, `TXT`, `NS`, `SRV`. Local overrides: `/etc/hosts`, `/etc/resolv.conf`, systemd-resolved.
```bash
dig api.example.com            # full answer, TTL, server used
dig +short api.example.com
dig @8.8.8.8 api.example.com   # bypass local resolver to test
resolvectl status              # resolver config on systemd-resolved hosts
```
Corporate reality: split-horizon DNS (internal names resolve only inside), proxies doing DNS for you, internal CAs. "Works by IP, fails by name" is a DNS problem until proven otherwise.

### 6.6 HTTP and HTTPS
Request anatomy:
```text
GET /v1/models HTTP/1.1
Host: llm.internal.example
Authorization: Bearer <token>
Accept: application/json

HTTP/1.1 200 OK
Content-Type: application/json
...
```
Status classes: 2xx success, 3xx redirect, 4xx client error (401 unauth, 403 forbidden, 404 not found, 429 rate-limited), 5xx server error (502 bad gateway = proxy could not get a valid reply from upstream, 503 unavailable, 504 gateway timeout).
Streaming matters for LLMs: Server-Sent Events / chunked responses need proxy buffering disabled (see Section 6.10).
```bash
curl -v https://example.com                   # shows DNS, TCP, TLS, request, response headers
curl -sS -o /dev/null -w "dns=%{time_namelookup} connect=%{time_connect} tls=%{time_appconnect} ttfb=%{time_starttransfer} total=%{time_total}\n" https://example.com
curl -H "Authorization: Bearer $TOKEN" -d '{"x":1}' -H "Content-Type: application/json" URL
```

### 6.7 TLS and certificates
```mermaid
sequenceDiagram
    participant C as Client
    participant S as Server
    C->>S: ClientHello (supported versions/ciphers, SNI = hostname)
    S-->>C: ServerHello + certificate chain + key share
    C->>C: validate chain to trusted root, check hostname, expiry
    C->>S: key share, Finished
    S-->>C: Finished
    Note over C,S: symmetric session keys, encrypted application data
```
Concepts: public/private key pair; certificate = public key + identity + signature by a CA; chain = leaf → intermediate → root; SNI lets one IP host many names; expiry and renewal; mTLS = client also presents a certificate.
```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null   # inspect chain
openssl x509 -in cert.pem -noout -subject -issuer -dates -ext subjectAltName
# Self-signed cert for lab use ONLY [EDU]
openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem -days 30 \
  -subj "/CN=lab.local" -addext "subjectAltName=DNS:lab.local"
```
Typical failures: expired certificate, missing intermediate, hostname mismatch (SAN), client lacks the corporate root CA, clock skew, TLS-intercepting corporate proxy (you must trust the proxy's CA inside containers and tools too).
Public automation: ACME (Let's Encrypt) via Caddy, Certbot or cert-manager (K8s). ⚠ VERIFY current docs before use.

### 6.8 Ports, sockets, firewalls, routing
```bash
ss -tlnp                       # TCP listeners
ss -tunap                      # all TCP/UDP with processes
nc -vz host 443                # TCP connect test
sudo ufw status verbose        # Ubuntu firewall front-end
sudo ufw default deny incoming
sudo ufw allow 22/tcp
sudo ufw allow 443/tcp
sudo ufw enable                # ⚠ allow SSH first or you lock yourself out
sudo nft list ruleset          # modern packet filter (iptables is legacy front-end on many systems)
```
Stateful firewall: allows return traffic of permitted outbound connections. Default-deny inbound is the baseline. Cloud equivalents: security groups / NSGs / firewall rules (stateful) and network ACLs (often stateless).
Routing: packet goes to destination if on-link; else to default gateway. `traceroute` shows hops. NAT rewrites source (SNAT) or destination (DNAT, port-forwarding). Docker uses NAT for published ports.

### 6.9 Reverse proxy and load balancing
```mermaid
flowchart LR
    U["Client"] -->|"HTTPS 443"| RP["Reverse proxy: TLS termination, routing, auth, rate limit"]
    RP -->|"HTTP 8080"| UI["Open WebUI"]
    RP -->|"HTTP 8000"| API["Backend API"]
    RP -->|"HTTP 8001"| LLM["Model server (internal only)"]
```
Why: one public entry point, TLS in one place, hide internal services, path/host routing, rate limiting, request logging, WebSocket and streaming support.
Load balancing algorithms: round robin, least connections, IP hash (sticky). Layer 4 (TCP) versus Layer 7 (HTTP aware). Health checks remove dead backends.
Options: Nginx, Caddy (automatic HTTPS), Traefik (container-aware), HAProxy, cloud load balancers, Kubernetes Ingress controllers.

### 6.10 Reverse proxy configuration (Nginx) [PROTO]
```nginx
# proxy/nginx.conf  (inside http {} or a conf.d include)
upstream api_backend {
    server api:8000;            # "api" is a Compose service name resolved by Docker DNS
    keepalive 16;
}

server {
    listen 80;
    server_name lab.local;
    return 301 https://$host$request_uri;      # force HTTPS
}

server {
    listen 443 ssl;
    server_name lab.local;
    ssl_certificate     /etc/nginx/certs/cert.pem;
    ssl_certificate_key /etc/nginx/certs/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    location /api/ {
        proxy_pass http://api_backend/;               # trailing slash strips /api/ prefix
        proxy_http_version 1.1;
        proxy_set_header Host $host;                  # preserve original host
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 300s;                      # long LLM responses
        proxy_buffering off;                          # needed for token streaming (SSE)
    }

    location / {
        proxy_pass http://webui:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;       # WebSocket support
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```
Common pitfalls: wrong trailing slash in `proxy_pass`, missing WebSocket headers, buffering breaks streaming, default timeouts too short for LLM calls, forgetting `X-Forwarded-*` so the app generates `http://` links.

### 6.10.1 HTTP request path through a proxy
```mermaid
sequenceDiagram
    participant B as Browser
    participant DNS as DNS
    participant P as Reverse proxy
    participant A as API container
    B->>DNS: lab.example.com?
    DNS-->>B: 203.0.113.10
    B->>P: TCP + TLS handshake (SNI)
    B->>P: GET /api/healthz
    P->>A: GET /healthz (X-Forwarded-For set)
    A-->>P: 200 OK
    P-->>B: 200 OK
```

### 6.11 VPNs, proxies, corporate restrictions
- **VPN:** encrypted tunnel making remote networks reachable (site-to-site or remote-access). Options: WireGuard, IPsec, OpenVPN. ⚠ VERIFY current docs. Concept: routes (which CIDRs go through the tunnel), DNS over VPN, MTU issues.
- **Forward proxy:** clients go through it for outbound access. Env vars `HTTP_PROXY`, `HTTPS_PROXY`, `NO_PROXY` (case sensitivity varies by tool). Docker daemon, apt, pip, npm and git each have separate proxy settings.
- **Corporate TLS inspection:** the proxy re-signs certificates. Tools fail with "certificate verify failed" until the corporate CA is installed in the OS store *and* in the specific tool/runtime/container trust store.
- **Air-gapped / restricted egress:** plan for internal mirrors (package repos, container registry, model storage). Critical for private AI deployments.

### 6.12 Network troubleshooting ladder
```mermaid
flowchart TD
    A["Cannot reach service"] --> B["1 Name resolves? dig"]
    B -->|"no"| B1["DNS issue: resolver, split-horizon, typo"]
    B -->|"yes"| C["2 IP reachable? ping / traceroute (ICMP may be blocked)"]
    C -->|"no"| C1["Routing, VPN down, security group, NACL"]
    C -->|"yes"| D["3 Port open? nc -vz host port"]
    D -->|"refused"| D1["Nothing listening or wrong port: ss on server"]
    D -->|"timeout"| D2["Firewall dropping silently: ufw, nft, SG"]
    D -->|"open"| E["4 TLS OK? openssl s_client"]
    E -->|"fail"| E1["Cert, chain, SNI, clock, CA trust"]
    E -->|"ok"| F["5 HTTP OK? curl -v"]
    F -->|"4xx or 5xx"| F1["Auth, routing, upstream error: proxy and app logs"]
```
Key distinction: **refused** (RST: host reachable, nothing listening) versus **timeout** (packets dropped: firewall/routing).
```bash
sudo tcpdump -i any -nn port 8000     # packet-level truth. Use sparingly, mind sensitive data.
mtr host                              # traceroute + loss over time (if installed)
```

### 6.13 Module 2 drills
- **2.A** `curl https://svc.corp` gives "certificate verify failed" only inside a container. Explain trust stores and fix.
- **2.B** `nc -vz` times out but `ss` shows the service listening. Find the firewall layer (host and cloud).
- **2.C** Browser shows 502 from the proxy. Distinguish upstream down vs wrong upstream port vs DNS in the proxy's network.
- **2.D** Chat response arrives all at once at the end instead of streaming. Identify proxy buffering.
- **2.E** Two VPC/office networks both use `10.0.0.0/16` and must be connected. Explain the problem and options.

### 6.14 Checkpoint
1. Why is `/24` 254 usable hosts? How many hosts in a `/27`?
2. Explain "connection refused" versus "timed out" with a likely cause for each.
3. What does a reverse proxy do on a TLS request, step by step?
4. Why can a request work with the IP but fail with the hostname?
5. What must change if your organisation proxy inspects TLS and a container tool fails?

---

## 7. Module 3 — Containerization

### 7.1 Why containers exist
Problem: "works on my machine." Different library versions, OS packages, Python versions, and manual setup steps make deployments fragile. A container packages the app plus its user-space dependencies into an image that runs the same way on any compatible Linux kernel.

### 7.2 VM versus container
```mermaid
flowchart TB
    subgraph VM["Virtual machines"]
        HW1["Hardware"] --> HYP["Hypervisor"]
        HYP --> G1["Guest OS + kernel + app A"]
        HYP --> G2["Guest OS + kernel + app B"]
    end
    subgraph CT["Containers"]
        HW2["Hardware"] --> HOST["Host OS + ONE shared kernel"]
        HOST --> RT["Container runtime"]
        RT --> C1["App A + libs"]
        RT --> C2["App B + libs"]
    end
```
| | VM | Container |
|---|---|---|
| Isolation | strong (separate kernel) | weaker (shared kernel) |
| Startup | seconds to minutes | milliseconds to seconds |
| Size | GBs | MBs to hundreds of MBs |
| Kernel | own | host's |
| Best for | strong isolation, different OS, multi-tenant boundary | packaging, density, fast deploys |

### 7.3 What a container really is (Linux primitives)
- **Namespaces** isolate *what a process can see*: PID, network, mount, UTS (hostname), IPC, user, cgroup.
- **cgroups** limit *what a process can use*: CPU, memory, IO, PIDs.
- **Union/overlay filesystem** layers image contents; the container adds a thin writable layer.
- **Capabilities / seccomp / AppArmor-SELinux** restrict privileged operations.
```bash
# [EDU] A "container" by hand: new PID + mount + UTS namespaces
sudo unshare --pid --fork --mount-proc --uts bash
hostname demo         # changes hostname only inside this namespace
ps aux                # shows only processes in this PID namespace; bash is PID 1
```
Embedded analogy: namespaces ≈ memory-protection partitions; cgroups ≈ OS timing/budget protection.

### 7.4 Container architecture
```mermaid
flowchart LR
    CLI["docker CLI"] -->|"REST API over unix socket"| D["dockerd (Docker daemon)"]
    D --> CD["containerd"]
    CD --> R["runc (OCI runtime)"]
    R --> P["Container process (namespaces + cgroups)"]
    D <--> REG["Registry: Docker Hub, GHCR, private"]
    D --> IMG["Image store (layers)"]
```
OCI standards define image format and runtime behavior, so Docker, Podman, containerd and Kubernetes interoperate. Mounting `/var/run/docker.sock` into a container gives it near-root control of the host (see M8).

### 7.5 Images, layers, and the build flow
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant CLI as docker CLI
    participant Bld as Build engine
    participant Reg as Registry
    participant Srv as Server
    Dev->>CLI: docker build -t myapi:1.0 .
    CLI->>Bld: context + Dockerfile
    Bld->>Bld: execute each instruction, cache layers
    Bld-->>CLI: image myapi:1.0
    Dev->>CLI: docker push registry/myapi:1.0
    CLI->>Reg: upload new layers
    Srv->>Reg: docker pull registry/myapi:1.0
    Srv->>Srv: docker run (create writable layer, start process)
```
Layer cache rule: order Dockerfile instructions from least to most frequently changing; copy dependency manifests before source to reuse the dependency layer.

### 7.6 Sample application used across the track [PROTO]
`app/requirements.txt`  (⚠ VERIFY: pin exact versions you tested; check for vulnerabilities)
```text
fastapi
uvicorn[standard]
prometheus-client
pytest
httpx
```
`app/main.py`
```python
"""[PROTO] Minimal API used for deployment labs: health, readiness, metrics, config, logging."""
import logging
import os
import time
from fastapi import FastAPI, Response, status
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# --- Configuration comes from environment variables (twelve-factor) ---
APP_ENV = os.getenv("APP_ENV", "dev")
DB_HOST = os.getenv("DB_HOST", "")           # empty = "no database dependency" in early labs
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# --- Logging goes to stdout/stderr; the platform (systemd/Docker/K8s) collects it ---
logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("myapi")

app = FastAPI(title="myapi")

# --- Metrics: counters and histograms exposed at /metrics for Prometheus ---
REQUESTS = Counter("http_requests_total", "Total HTTP requests", ["path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["path"])

@app.middleware("http")
async def metrics_mw(request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    path = request.url.path
    LATENCY.labels(path).observe(time.perf_counter() - start)
    REQUESTS.labels(path, str(response.status_code)).inc()
    return response

@app.get("/healthz")
def healthz():
    """Liveness: 'the process is alive and can answer'. Must NOT depend on external services."""
    return {"status": "ok"}

@app.get("/readyz")
def readyz(response: Response):
    """Readiness: 'I can serve traffic now'. May check dependencies (DB, model server)."""
    if DB_HOST and not _db_reachable(DB_HOST):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "not ready", "reason": "db unreachable"}
    return {"status": "ready"}

def _db_reachable(host: str, port: int = 5432, timeout: float = 1.0) -> bool:
    import socket
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False

@app.get("/")
def root():
    log.info("root called env=%s", APP_ENV)
    return {"service": "myapi", "env": APP_ENV}

@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
```
`app/tests/test_main.py`
```python
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_healthz():
    r = client.get("/healthz")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_root():
    assert client.get("/").status_code == 200
```
Run locally (from `app/`):
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
uvicorn main:app --host 0.0.0.0 --port 8000
```
Key difference to internalize: **liveness** (restart me if I'm dead) versus **readiness** (don't send me traffic yet). Mixing them causes restart storms when a dependency is down.

### 7.7 Dockerfile [PROD pattern, validate for your environment]
```dockerfile
# docker/Dockerfile
# syntax=docker/dockerfile:1

# ---------- Stage 1: build dependencies (can contain compilers; not shipped) ----------
FROM python:3.12-slim AS builder     # ⚠ VERIFY: pin a tested tag or digest, not "latest"
WORKDIR /build
COPY app/requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# ---------- Stage 2: runtime image (small, non-root) ----------
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
# Create an unprivileged user; containers should not run as root.
RUN useradd --system --uid 10001 --no-create-home appuser
WORKDIR /app
COPY --from=builder /install /usr/local   # copy only installed packages from stage 1
COPY app/ /app/
USER appuser
EXPOSE 8000                               # documentation only; does not publish the port
# Exec-form CMD: the app is PID 1 and receives signals (graceful shutdown)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```
`.dockerignore` (keeps secrets and junk out of the build context)
```text
.git
.venv
__pycache__
*.pyc
.env
*.pem
node_modules
```
Instruction reference: `FROM` base, `WORKDIR`, `COPY` vs `ADD` (prefer COPY), `RUN` (build time), `ENV`, `ARG` (build-time variable; not for secrets), `EXPOSE`, `USER`, `ENTRYPOINT` vs `CMD`, `HEALTHCHECK`.
**Never** bake secrets into images: anything in a layer can be extracted, even if a later layer deletes it.

### 7.8 Core Docker commands
```bash
docker build -t myapi:dev -f docker/Dockerfile .
docker run --rm -p 8000:8000 --name myapi myapi:dev       # -p host:container, --rm cleanup on exit
docker run -d --restart unless-stopped -e APP_ENV=prod -p 127.0.0.1:8000:8000 myapi:dev
docker ps -a                                              # running and stopped containers
docker logs -f --tail 100 myapi
docker exec -it myapi sh                                  # shell inside running container
docker inspect myapi | jq '.[0].State, .[0].NetworkSettings'
docker stats                                              # live CPU/mem per container
docker image ls; docker history myapi:dev                 # layers and sizes
docker system df                                          # disk used by images, containers, volumes
docker system prune                                       # ⚠ deletes unused objects; read the prompt
```
Publishing `-p 8000:8000` binds on all host interfaces (and Docker's iptables rules can bypass host firewall tools like ufw). For local-only exposure use `-p 127.0.0.1:8000:8000`. ⚠ VERIFY current Docker firewall interaction in docs.

### 7.9 Volumes and persistent storage
Container filesystem is ephemeral. Options:
| Type | Syntax | Use |
|---|---|---|
| Named volume | `-v pgdata:/var/lib/postgresql/data` | DB data, managed by Docker (preferred for persistence) |
| Bind mount | `-v /host/path:/container/path` | Config files, dev source code; host permissions matter |
| tmpfs | `--tmpfs /tmp` | Memory-only scratch |
```bash
docker volume create pgdata
docker volume inspect pgdata
# Backup a volume (pattern): run a throwaway container that tars it
docker run --rm -v pgdata:/data -v "$PWD":/backup alpine tar czf /backup/pgdata.tgz -C /data .
```
Permission trap: UID inside the container must be able to write the mounted path. Model weights (large) and databases belong on volumes, never in the image layer you rebuild often.

### 7.10 Container networking
```mermaid
flowchart LR
    subgraph HOST["Docker host"]
        subgraph BR["user-defined bridge network: appnet"]
            W["webui container"]
            A["api container"]
            D["db container"]
        end
        PORT["host port 443/80 published"]
    end
    PORT --> W
    W -->|"DNS name api:8000"| A
    A -->|"DNS name db:5432"| D
```
- Default `bridge`: containers talk by IP only.
- **User-defined bridge** (and Compose networks): built-in DNS by container/service name. Use these.
- `host` network: shares host's network stack (no isolation; Linux only semantics).
- `localhost` inside a container means *that container*, not the host. Classic bug: app configured to reach DB at `localhost`.
- Reaching the host from a container: `host.docker.internal` works on Docker Desktop; on Linux you must add `--add-host=host.docker.internal:host-gateway` ⚠ VERIFY.
- Publish only what must be reachable from outside the host; keep DB and model servers on internal networks.

### 7.11 Environment configuration
```bash
docker run -e APP_ENV=prod --env-file ./app.env myapi:dev
# Secrets: prefer Compose/Swarm secrets or orchestrator secrets mounted as files, not env vars in compose YAML committed to Git.
```

### 7.12 Docker Compose
Problem solved: describing a multi-container application (services, networks, volumes, env, dependencies) in one declarative file.
```yaml
# docker/compose.yaml   [PROTO]  ("version:" key is obsolete in current Compose; ⚠ VERIFY spec)
services:
  proxy:
    image: nginx:stable                       # ⚠ VERIFY tag; pin
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ../proxy/nginx.conf:/etc/nginx/conf.d/default.conf:ro   # read-only bind mount
      - ../proxy/certs:/etc/nginx/certs:ro
    depends_on:
      api:
        condition: service_healthy            # start after api reports healthy
    networks: [appnet]

  api:
    build:
      context: ..
      dockerfile: docker/Dockerfile
    environment:
      APP_ENV: "prod"
      DB_HOST: "db"                           # service name = DNS name on appnet
    env_file:
      - ./secrets.env                         # keep out of Git (.gitignore)
    healthcheck:
      test: ["CMD", "python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/healthz', timeout=2)"]
      interval: 10s
      timeout: 3s
      retries: 5
      start_period: 10s
    restart: unless-stopped
    networks: [appnet]
    # no "ports:" -> not reachable from outside the host except through the proxy

  db:
    image: postgres:16                        # ⚠ VERIFY supported major version
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password   # supported by the official image
      POSTGRES_DB: appdb
    secrets: [db_password]
    volumes:
      - pgdata:/var/lib/postgresql/data       # persistence
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 3s
      retries: 5
    restart: unless-stopped
    networks: [appnet]

networks:
  appnet: {}

volumes:
  pgdata: {}

secrets:
  db_password:
    file: ./db_password.txt                   # file with 600 perms, not committed
```
```bash
docker compose -f docker/compose.yaml up -d --build
docker compose -f docker/compose.yaml ps
docker compose -f docker/compose.yaml logs -f api
docker compose -f docker/compose.yaml exec api sh
docker compose -f docker/compose.yaml down            # stop and remove (volumes kept)
docker compose -f docker/compose.yaml down -v         # ⚠ also deletes named volumes (data loss)
docker compose -f docker/compose.yaml config          # validate and print resolved config
```
`depends_on` without a health condition only orders *start*, not *readiness*. Apps should also retry dependency connections.

### 7.13 Registries
Docker Hub, GitHub Container Registry (GHCR), cloud registries (ECR, ACR, Artifact Registry), self-hosted (Harbor, Gitea/GitLab registry). Concepts: repository, tag (mutable), digest (`@sha256:...`, immutable), authentication, retention, vulnerability scanning, mirroring for restricted networks.
```bash
docker tag myapi:dev ghcr.io/<org>/myapi:1.0.0
docker login ghcr.io
docker push ghcr.io/<org>/myapi:1.0.0
```
Best practice: deploy by **digest or immutable version tag**, never `latest`.

### 7.14 Image security (introduction; deepened in M8)
- Minimal base images (slim/distroless), multi-stage builds.
- Run as non-root; drop capabilities: `--cap-drop ALL`, `--read-only`, `--security-opt no-new-privileges`.
- Scan images (Trivy, Grype, Docker Scout ⚠ VERIFY availability) and rebuild regularly.
- Pin dependencies; generate an SBOM (Syft concept); sign images (Cosign concept).
- Never mount the Docker socket into app containers; never use `--privileged` without a written reason.

### 7.15 Container debugging
```mermaid
flowchart TD
    A["Container problem"] --> B{"docker ps -a: state?"}
    B -->|"Exited"| C["docker logs; check exit code: 0 clean, 1 app error, 137 SIGKILL/OOM, 139 segfault, 143 SIGTERM"]
    B -->|"Restarting loop"| D["Crash on start: bad config, missing env, wrong entrypoint, dependency not ready"]
    B -->|"Up but unreachable"| E["Port published? bind address 0.0.0.0 inside? network and DNS names? proxy?"]
    B -->|"Up but unhealthy"| F["Healthcheck command wrong or app too slow: docker inspect health log"]
    C --> G["docker inspect: OOMKilled true?"]
```
```bash
docker logs --tail 200 <c>
docker inspect --format '{{.State.ExitCode}} {{.State.OOMKilled}}' <c>
docker exec -it <c> sh                       # may lack tools in slim images
docker run --rm -it --entrypoint sh myapi:dev     # start the image with a shell instead of the app
docker run --rm --network container:<c> nicolaka/netshoot   # attach a toolbox to that container's network namespace ⚠ VERIFY image
docker events                                # daemon event stream
```
Frequent causes: app binds `127.0.0.1` inside container (unreachable from outside → must bind `0.0.0.0`), wrong working directory, file permission denied on a volume, missing env var, port already in use on host, architecture mismatch (arm64 vs amd64).

### 7.16 Module 3 drills
- **3.A** Container exits immediately with code 1. Find the missing env var from logs.
- **3.B** `docker run -p 8000:8000` works but `curl localhost:8000` is empty-reply. App binds 127.0.0.1.
- **3.C** Compose: `api` crashes at start because DB not ready. Fix with health check and retry logic.
- **3.D** Image is 1.4 GB. Reduce using slim base, multi-stage, `.dockerignore`.
- **3.E** After `down -v`, data is gone. Explain volumes and propose a backup routine.

### 7.17 Checkpoint
1. What isolation does a namespace give versus a cgroup?
2. Why do secrets not belong in image layers?
3. Why can `localhost` break inter-container communication?
4. What is the difference between liveness and readiness?
5. Explain why containers share a kernel and what security consequence that has.

---

## 8. Module 4 — Cloud Computing

### 8.1 Why it exists
Rent capacity instead of owning it; provision in minutes through APIs; pay for use; use managed services for undifferentiated work (databases, load balancers, identity). The trade-offs: cost control, vendor lock-in, shared-responsibility security, data residency, egress cost and latency.

### 8.2 Service models
```mermaid
flowchart TB
    subgraph IaaS["IaaS: you manage OS and up"]
        A1["VMs, block storage, VPC networking"]
    end
    subgraph PaaS["PaaS: you manage app and data"]
        A2["App platforms, managed DBs, managed Kubernetes"]
    end
    subgraph SaaS["SaaS: you manage configuration and users"]
        A3["Email, CRM, hosted LLM chat products"]
    end
    IaaS --> PaaS --> SaaS
```
Shared responsibility: provider secures the cloud *of* the infrastructure; you secure what you put *in* it (IAM, configuration, data, OS patching on IaaS).

### 8.3 Core building blocks
| Block | Concept | Notes |
|---|---|---|
| Compute | VMs, instance types, autoscaling groups, serverless functions, container services | GPU instances exist; availability and quotas vary ⚠ VERIFY |
| Storage | block (disk), file (NFS/SMB), object (S3-style) | object storage = HTTP API for blobs, lifecycle rules, versioning |
| Networking | VPC/VNet, subnets, route tables, gateways, NAT, security groups, peering, VPN, private endpoints | public vs private subnet |
| Databases | managed relational, NoSQL, caches | backups, failover, patching handled by provider |
| IAM | identities, roles, policies, short-lived credentials | least privilege, no long-lived keys in code |
| Observability | provider logs/metrics/audit trails | audit log is a security control |
| Cost | tagging, budgets, alerts, right-sizing, reserved/spot discounts | egress and idle resources are common surprises |

### 8.4 Typical cloud network
```mermaid
flowchart TB
    INT["Internet"] --> IGW["Internet gateway"]
    IGW --> LB["Load balancer (public subnet)"]
    subgraph VPC["VPC 10.0.0.0/16"]
        subgraph PUB["Public subnet 10.0.1.0/24"]
            LB
            NAT["NAT gateway / bastion"]
        end
        subgraph PRIV["Private subnet 10.0.2.0/24"]
            APP["App VMs or containers"]
        end
        subgraph DATA["Data subnet 10.0.3.0/24"]
            DB["Managed database"]
        end
    end
    LB --> APP --> DB
    APP -->|"outbound via"| NAT --> IGW
```
Rule: only the load balancer is internet-facing; apps and databases live in private subnets; administrators reach them through a bastion/VPN/SSM-style service rather than public SSH.

### 8.5 Provider comparison method (AWS, Azure, GCP)
Study conceptually first; **do not assume service names map one-to-one.** Use this comparison matrix when evaluating, filling cells from *official* documentation ⚠ VERIFY:

| Concern | AWS | Azure | GCP | Compare on |
|---|---|---|---|---|
| Virtual machines | EC2 | Virtual Machines | Compute Engine | instance families, GPU availability, pricing |
| Object storage | S3 | Blob Storage | Cloud Storage | consistency, tiers, egress |
| Virtual network | VPC | VNet | VPC | scope (regional/global), subnet model |
| Identity | IAM | Entra ID + RBAC | Cloud IAM | policy model, org integration |
| Managed Kubernetes | EKS | AKS | GKE | control-plane cost, upgrades |
| Container registry | ECR | ACR | Artifact Registry | scanning, geo-replication |
| Secrets | Secrets Manager / SSM | Key Vault | Secret Manager | rotation, access model |
| Monitoring | CloudWatch | Azure Monitor | Cloud Monitoring | integration, cost |

**Selection criteria for the primary practice platform:** free-tier or credits available to you, your organisation/customer's likely platform (FDE relevance), quality of docs, region availability in or near Egypt/EU, GPU instance access, how well Terraform support and your target employers align. Decide *after* conceptual study, and record the decision in Section 17.

### 8.6 Cost management basics
- Tag everything (owner, project, env, expiry).
- Set budget alerts on day 1.
- Stop or destroy lab resources (`terraform destroy`).
- Know egress charges, NAT gateway charges, idle load balancers, unattached disks, public IPv4 charges ⚠ VERIFY current pricing.
- Right-size with real metrics; use spot/preemptible only for interruptible work.
Cloud GPU rental versus buying GPUs is a Track 9/12 decision; here learn how to *measure* usage so the decision has data.

### 8.7 Cloud security basics
- Enable MFA on the root/owner account; do not use it for daily work.
- Use roles and short-lived credentials; no access keys in Git.
- Private subnets, security groups default-deny, public access only where intended.
- Encrypt at rest and in transit; manage keys (KMS concept).
- Turn on audit logging; alert on risky actions.
- Public object storage buckets are a classic breach source.

### 8.8 Module 4 drills
- **4.A** An app VM in a private subnet cannot install packages. Diagnose route table/NAT.
- **4.B** Cloud bill spike: list top 5 candidate causes and the data you would check.
- **4.C** A developer committed a cloud access key. List the response steps (revoke, rotate, audit, purge history, prevent).
- **4.D** Choose between VM + Compose, managed container service, and managed Kubernetes for a small internal AI tool. Justify.

### 8.9 Checkpoint
1. Explain shared responsibility with one IaaS and one SaaS example.
2. Why put the database in a private subnet?
3. What changes when you move from "a VM you SSH into" to "managed container service"?
4. Name three cost traps and how to detect each.

---

## 9. Module 5 — Deployment Engineering and CI/CD

### 9.1 Why it exists
Manual deployments are slow, inconsistent, unreviewed, and unrecoverable. CI/CD makes every change pass the same automated checks and reach production through the same path, with an easy way back.

Embedded analogy: your ASPICE-style flow (requirements → build → unit test → integration → release baseline) is CI/CD with stricter evidence. A Jenkins/GitLab pipeline running GTest and static analysis (Parasoft) is exactly CI.

### 9.2 Environments
```mermaid
flowchart LR
    DEV["Dev: fast feedback, may be broken"] --> STG["Staging: production-like, release candidates tested"]
    STG --> PRD["Production: real users, controlled change"]
```
Principles: same artifact promoted across environments; only *configuration* differs; production data does not flow down without anonymization; separate credentials per environment.

### 9.3 Pipeline flow
```mermaid
flowchart LR
    C["Commit / pull request"] --> L["Lint + static analysis"]
    L --> T["Unit tests"]
    T --> B["Build image"]
    B --> S["Security scan"]
    S --> P["Push to registry (immutable tag)"]
    P --> DS["Deploy to staging"]
    DS --> IT["Integration / smoke tests"]
    IT --> AP{"Approval"}
    AP -->|"yes"| DP["Deploy to production"]
    DP --> V["Verify health + metrics"]
    V -->|"fail"| RB["Rollback"]
```
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git host
    participant CI as CI runner
    participant Reg as Registry
    participant Stg as Staging
    participant Prd as Production
    Dev->>Git: push branch, open pull request
    Git->>CI: trigger pipeline
    CI->>CI: lint, test, build, scan
    CI->>Reg: push image (tag = commit SHA)
    Dev->>Git: merge to main (after review)
    Git->>CI: trigger deploy pipeline
    CI->>Stg: deploy image SHA
    CI->>Stg: smoke tests
    CI->>Prd: deploy after approval
    CI->>Prd: verify /readyz and metrics
```

### 9.4 Git-based workflows
- **Trunk-based** (short-lived branches, frequent merge, feature flags) versus **GitFlow** (long-lived develop/release branches). Trunk-based suits continuous delivery; GitFlow is common in regulated, release-train contexts (like automotive).
- Protect `main`: required reviews, required status checks, no force push.
- Conventional commits, semantic versioning for releases, tags mark releases.

### 9.5 Continuous integration / delivery / deployment
| Term | Meaning |
|---|---|
| CI | merge often; every change auto built and tested |
| Continuous delivery | every passing change is *deployable*; release is a manual decision |
| Continuous deployment | every passing change deploys automatically |

### 9.6 CI workflow example (GitHub Actions) [PROTO]
```yaml
# .github/workflows/ci.yml
# ⚠ VERIFY: action major versions and syntax against docs.github.com before use.
name: ci
on:
  pull_request:
  push:
    branches: [main]

permissions:                # least privilege for the automatic GITHUB_TOKEN
  contents: read
  packages: write           # needed to push to GHCR

env:
  IMAGE: ghcr.io/${{ github.repository }}/myapi

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
          cache: pip
      - run: pip install -r app/requirements.txt
      - run: pytest -q app/tests          # fail the pipeline if tests fail

  build-and-push:
    needs: test                           # only after tests pass
    if: github.ref == 'refs/heads/main'   # publish only from main
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v6
        with:
          context: .
          file: docker/Dockerfile
          push: true
          tags: |
            ${{ env.IMAGE }}:${{ github.sha }}
      # Next steps to add in Project 6: image scan, deploy job with environment protection.

  deploy-staging:
    needs: build-and-push
    runs-on: ubuntu-latest
    environment: staging                  # environment secrets + optional manual approval
    steps:
      - name: Deploy over SSH (concept)
        run: |
          echo "Deploy ${{ env.IMAGE }}:${{ github.sha }} to staging"
          # Real step: ssh to the server, `docker compose pull && docker compose up -d`, then curl /readyz.
```
Equivalent systems: GitLab CI, Jenkins, Azure DevOps, CircleCI. Concepts transfer (stages, jobs, runners, artifacts, secrets, environments).
CI security: never print secrets, restrict who can trigger deploy jobs, treat pull requests from forks as untrusted, pin third-party actions by commit SHA for high-security work.

### 9.7 Release strategies
```mermaid
flowchart TB
    subgraph R["Rolling update"]
        R1["Replace instances gradually"]
    end
    subgraph BG["Blue-green"]
        B1["Blue (live)"]
        B2["Green (new)"]
        B3["Switch traffic at once"]
    end
    subgraph CAN["Canary"]
        C1["Send 5 percent traffic to new version"]
        C2["Watch metrics"]
        C3["Increase or roll back"]
    end
```
| Strategy | Pros | Cons |
|---|---|---|
| Rolling | simple, no extra capacity | mixed versions during rollout; slower rollback |
| Blue-green | instant switch and rollback | double capacity; DB migrations tricky |
| Canary | limited blast radius, real-traffic validation | needs traffic splitting and metrics |
| Recreate | simplest | downtime |
Database changes: use backward-compatible migrations (expand → migrate → contract) so old and new versions can coexist.

### 9.8 Rollbacks
Rollback must be rehearsed, not theoretical: keep previous image versions, keep the migration plan reversible, know the decision criteria (error rate, latency, failed health checks), and automate where possible.
```bash
# Compose-style rollback concept: redeploy previous immutable tag
IMAGE_TAG=<previous-sha> docker compose up -d
```

### 9.9 Configuration management
- Config separate from code; per-environment values in a config repo or a secret store.
- Avoid snowflake servers: all server state reproducible from code (IaC, Ansible concept).
- Validate configuration in CI (`docker compose config`, `terraform validate`, `kubectl --dry-run=client`).

### 9.10 Artifact management
Artifacts: container images, Python wheels, build outputs, SBOMs, test reports. Use immutable, versioned, traceable artifacts (link to commit SHA). Retention policies prevent unbounded storage.

### 9.11 Infrastructure as Code and Terraform
Problem: clicking in a console is unrepeatable and unreviewable. IaC describes infrastructure in code: reviewable, versioned, reproducible.
Embedded analogy: declarative ARXML configuration generating code, versus hand-editing generated files.

```mermaid
flowchart LR
    CODE["*.tf files (desired state)"] --> PLAN["terraform plan: diff desired vs state"]
    STATE[("State file: what Terraform believes exists")] --> PLAN
    PLAN --> APPLY["terraform apply"]
    APPLY --> API["Cloud provider API"]
    API --> RES["Real resources"]
    APPLY --> STATE
```
Concepts: providers, resources, variables, outputs, data sources, modules, state (store remotely with locking for teams; **state can contain secrets**), drift, `plan` before `apply`, `destroy` for labs.
```hcl
# infra/terraform/main.tf   [EDU, AWS-flavored illustration; ⚠ VERIFY provider/resources before use]
terraform {
  required_version = ">= 1.5"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"            # constrain provider versions
    }
  }
}

provider "aws" {
  region = var.region
}

variable "region"       { type = string, default = "eu-central-1" }
variable "allowed_cidr" { type = string, description = "Your office/home public IP as /32" }

resource "aws_security_group" "api" {
  name        = "api-sg"
  description = "Allow HTTPS from anywhere, SSH from one admin IP"
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.allowed_cidr]   # least privilege: never 0.0.0.0/0 for SSH
  }
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = { Project = "track11-lab", Owner = "lab-user", Env = "lab" }
}

# aws_instance, networking, and outputs added in Project 7.
output "sg_id" { value = aws_security_group.api.id }
```
```bash
terraform init        # download providers, init backend
terraform fmt         # format
terraform validate    # syntax + internal consistency
terraform plan -out tfplan
terraform apply tfplan
terraform destroy     # lab cleanup (avoid cost)
```
Alternatives: OpenTofu (fork, ⚠ VERIFY status), Pulumi (general-purpose languages), CloudFormation/Bicep (provider-native), Ansible (configuration management; complementary).

### 9.12 Deployment automation patterns
| Pattern | How | When |
|---|---|---|
| SSH + Compose pull | CI SSHes to host, `docker compose pull && up -d` | Small single-host deployments |
| Registry watch | agent pulls new images | simple but less controlled |
| GitOps | Git repo is desired state; controller (Argo CD/Flux ⚠ VERIFY) reconciles cluster | Kubernetes environments |
| Managed platform deploy | cloud service API | when using PaaS |

### 9.13 Module 5 drills
- **5.A** Pipeline passes but production runs old code. Find the tag/digest mismatch.
- **5.B** Deployment succeeded; 2 minutes later error rate spikes. Walk through rollback decision and execution.
- **5.C** `terraform plan` shows it will destroy a database. Explain how to stop and investigate (drift, rename, `lifecycle`).
- **5.D** Secrets leaked in CI logs. Identify how, and prevent.

### 9.13.1 Checkpoint
1. Difference between continuous delivery and continuous deployment?
2. Why tag images with commit SHA rather than `latest`?
3. What is Terraform state and why is it sensitive?
4. When is blue-green a poor choice?

---

## 10. Module 6 — Orchestration and Distributed Systems

> **Gate G5 before starting:** you must be able to explain what Compose on one host cannot do. If not, return to M3/M5.

### 10.1 Why orchestration exists
Compose runs containers on **one host**. Real needs: multiple nodes, automatic rescheduling when a node dies, rolling updates, scaling replicas, service discovery across nodes, centralized secrets/config, health-based self-healing, resource quotas. Orchestrators solve placement and lifecycle of many containers across many machines.

When **not** to use Kubernetes: one server, small team, few services. Compose + good CI is often the right answer. Kubernetes adds real operational cost. A good FDE chooses on requirements, not fashion.

### 10.2 Microservices and communication
```mermaid
flowchart LR
    GW["API gateway"] --> U["user-service"]
    GW --> O["order-service"]
    O -->|"sync HTTP/gRPC"| U
    O -->|"async event"| Q[("Message queue")]
    Q --> N["notification-service"]
    U --> DB1[("DB A")]
    O --> DB2[("DB B")]
```
Trade-offs versus monolith: independent deploy/scale and team autonomy versus network failures, latency, distributed debugging, data consistency, operational overhead. Patterns: timeouts, retries with backoff and jitter, circuit breakers, idempotency, bulkheads, back-pressure. Fallacies of distributed computing: the network is *not* reliable, latency is *not* zero.
Embedded analogy: ECU network with multiple nodes, signal timeouts, E2E protection ↔ distributed service communication failures.

### 10.3 Kubernetes architecture
```mermaid
flowchart TB
    subgraph CP["Control plane"]
        API["kube-apiserver"]
        ETCD[("etcd: cluster state")]
        SCH["kube-scheduler"]
        CM["controller-manager"]
    end
    subgraph N1["Worker node 1"]
        KL1["kubelet"]
        KP1["kube-proxy / networking"]
        CR1["container runtime (containerd)"]
        P1["Pod"]
        P2["Pod"]
    end
    subgraph N2["Worker node 2"]
        KL2["kubelet"]
        CR2["container runtime"]
        P3["Pod"]
    end
    USER["kubectl / CI"] --> API
    API <--> ETCD
    SCH --> API
    CM --> API
    KL1 --> API
    KL2 --> API
    KL1 --> CR1 --> P1
    CR1 --> P2
    KL2 --> CR2 --> P3
```
Core idea: **declarative desired state + reconciliation loops.** You declare "3 replicas of image X"; controllers continuously compare actual vs desired state and act.

### 10.3.1 Deployment rollout flow
```mermaid
sequenceDiagram
    participant U as kubectl apply
    participant API as API server
    participant DC as Deployment controller
    participant RS as ReplicaSet controller
    participant SC as Scheduler
    participant KL as kubelet
    U->>API: Deployment (image v2, 3 replicas)
    API->>DC: change event
    DC->>API: create new ReplicaSet (v2)
    RS->>API: create Pods
    SC->>API: bind Pod to node
    KL->>KL: pull image, start container, run probes
    KL->>API: Pod Ready
    DC->>API: scale old ReplicaSet down (rolling)
```

### 10.4 Objects you must know
| Object | Purpose |
|---|---|
| Pod | smallest unit: one or more tightly coupled containers sharing network/storage |
| ReplicaSet / Deployment | keeps N identical pods running; manages rolling updates and rollbacks |
| StatefulSet | stable identity and storage for stateful workloads (DBs) |
| DaemonSet | one pod per node (log agents, GPU device plugin) |
| Job / CronJob | run-to-completion and scheduled tasks (batch, fine-tuning jobs) |
| Service | stable virtual IP and DNS name in front of changing pods (ClusterIP, NodePort, LoadBalancer) |
| Ingress / Gateway API | HTTP(S) routing into the cluster via a controller (⚠ VERIFY current recommended API) |
| ConfigMap / Secret | configuration / sensitive data (Secrets are base64-encoded, **not encrypted by default**; enable encryption at rest and RBAC) |
| PersistentVolume / PVC / StorageClass | durable storage abstraction |
| Namespace | logical isolation and policy scope |
| ServiceAccount / RBAC | identities and permissions inside the cluster |
| NetworkPolicy | pod-level firewall rules (needs CNI support) |
| HorizontalPodAutoscaler | scale replicas on metrics |
| ResourceQuota / LimitRange | namespace limits and defaults |

### 10.5 Manifests (annotated) [PROTO]
```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: myapi
  namespace: demo
spec:
  replicas: 3
  selector:
    matchLabels: { app: myapi }          # must match template labels
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0                   # never drop below desired capacity during rollout
      maxSurge: 1                         # allow 1 extra pod while updating
  template:
    metadata:
      labels: { app: myapi }
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
      containers:
        - name: api
          image: ghcr.io/<org>/myapi:<commit-sha>    # immutable tag
          ports:
            - containerPort: 8000
          env:
            - name: APP_ENV
              valueFrom: { configMapKeyRef: { name: myapi-config, key: APP_ENV } }
            - name: DB_PASSWORD
              valueFrom: { secretKeyRef: { name: myapi-secret, key: DB_PASSWORD } }
          resources:
            requests: { cpu: "100m", memory: "128Mi" }   # scheduler uses requests for placement
            limits:   { memory: "256Mi" }                # exceeding memory limit => OOMKilled
          livenessProbe:                                 # restart if failing
            httpGet: { path: /healthz, port: 8000 }
            initialDelaySeconds: 10
            periodSeconds: 10
          readinessProbe:                                # remove from Service endpoints if failing
            httpGet: { path: /readyz, port: 8000 }
            periodSeconds: 5
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities: { drop: ["ALL"] }
---
# k8s/service.yaml
apiVersion: v1
kind: Service
metadata: { name: myapi, namespace: demo }
spec:
  selector: { app: myapi }               # routes to Ready pods with this label
  ports:
    - port: 80
      targetPort: 8000
---
# k8s/ingress.yaml   (requires an Ingress controller installed)
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata: { name: myapi, namespace: demo }
spec:
  tls:
    - hosts: ["api.lab.example"]
      secretName: api-tls
  rules:
    - host: api.lab.example
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service: { name: myapi, port: { number: 80 } }
---
# k8s/hpa.yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata: { name: myapi, namespace: demo }
spec:
  scaleTargetRef: { apiVersion: apps/v1, kind: Deployment, name: myapi }
  minReplicas: 2
  maxReplicas: 6
  metrics:
    - type: Resource
      resource: { name: cpu, target: { type: Utilization, averageUtilization: 70 } }
```
CPU `requests` vs `limits`: requests affect scheduling and share; CPU limits throttle (often debated, ⚠ review current guidance); memory limit kills.

### 10.6 Service discovery and networking
Each Service gets a DNS name `<svc>.<namespace>.svc.cluster.local`. Pods get IPs from the cluster network (CNI plugin: Calico, Cilium, Flannel ⚠ VERIFY). kube-proxy or eBPF dataplane routes Service IPs to pod endpoints.
```mermaid
flowchart LR
    C["Client pod"] -->|"DNS: myapi.demo"| DNS["CoreDNS"]
    DNS -->|"ClusterIP"| C
    C --> SVC["Service ClusterIP"]
    SVC --> P1["Pod 1 (Ready)"]
    SVC --> P2["Pod 2 (Ready)"]
    SVC -.-x P3["Pod 3 (NotReady: excluded)"]
```

### 10.7 Storage
PVC requests storage; StorageClass provisions a PV dynamically. Access modes matter (`ReadWriteOnce`, `ReadWriteMany`, ⚠ VERIFY which your CSI driver supports). Stateful workloads: StatefulSet, backups, and an honest question of whether the DB should be managed outside the cluster.

### 10.8 kubectl essentials
```bash
kubectl config get-contexts; kubectl config use-context <ctx>   # ⚠ always check the context before acting
kubectl get nodes -o wide
kubectl get pods -A
kubectl -n demo get deploy,po,svc,ingress
kubectl -n demo describe pod <pod>              # events at the bottom: the first place to look
kubectl -n demo logs <pod> [-c container] [--previous]   # --previous = logs of the crashed instance
kubectl -n demo exec -it <pod> -- sh
kubectl -n demo port-forward svc/myapi 8080:80  # local debugging tunnel
kubectl apply -f k8s/ ; kubectl diff -f k8s/
kubectl -n demo rollout status deploy/myapi
kubectl -n demo rollout undo deploy/myapi       # rollback
kubectl -n demo top pod                         # needs metrics-server
kubectl auth can-i list secrets --as system:serviceaccount:demo:default
kubectl get events -A --sort-by=.lastTimestamp
```
Local practice clusters: kind, minikube, k3d, k3s ⚠ VERIFY install pages.

### 10.9 Troubleshooting decision tree
```mermaid
flowchart TD
    A["Pod not healthy"] --> B{"kubectl get pod STATUS"}
    B -->|"Pending"| C["describe: insufficient resources, taints, unbound PVC, node selector"]
    B -->|"ImagePullBackOff / ErrImagePull"| D["wrong image/tag, registry auth (imagePullSecret), network egress, rate limit"]
    B -->|"CrashLoopBackOff"| E["logs --previous: app error, missing config/secret, bad command; probes too aggressive"]
    B -->|"OOMKilled (describe)"| F["memory limit too low or leak: raise limit, fix app"]
    B -->|"Running but not Ready"| G["readiness probe failing: path, port, dependency"]
    B -->|"Running Ready but unreachable"| H["Service selector/labels, targetPort, Ingress rules, NetworkPolicy, DNS"]
```
Service shows no endpoints? `kubectl get endpoints myapi` — empty almost always means label/selector mismatch or no Ready pods.

### 10.10 Module 6 drills
- **6.A** Rollout stuck: new pods `Pending` due to resource requests above any node's capacity.
- **6.B** `CrashLoopBackOff` because liveness probe path is wrong; app is fine. Distinguish and fix.
- **6.C** Service has no endpoints: label typo.
- **6.D** Secret value changed but pods still use old value (env vars read at start). Explain and fix.
- **6.E** Pod OOMKilled intermittently under load; tune requests/limits using metrics.

### 10.11 Checkpoint
1. What problems does Compose not solve that Kubernetes does?
2. Explain reconciliation loops with an example.
3. Liveness vs readiness in Kubernetes terms, and what each failure causes.
4. Why are Kubernetes Secrets not automatically secure?
5. When would you recommend *against* Kubernetes for a customer?

---

## 11. Module 7 — Observability and Reliability

### 11.1 Why it exists
You cannot operate what you cannot see. Production systems fail in ways tests did not predict; observability lets you ask new questions of a running system.
Embedded analogy: DLT logging, trace, watchdog supervision, diagnostic trouble codes (DTCs) ↔ logs, traces, health checks, alerts.

### 11.2 Three pillars (plus events)
| Pillar | Question | Tools (examples ⚠ VERIFY) |
|---|---|---|
| Logs | what happened, in detail? | journald, Loki, Elasticsearch/OpenSearch |
| Metrics | how much / how fast, over time? | Prometheus, Grafana |
| Traces | where did the time go across services? | OpenTelemetry, Tempo, Jaeger |
Good logs are structured (JSON), include correlation/request IDs, avoid secrets and personal data, and have sensible levels.

### 11.3 Metrics model and Prometheus flow
Types: **counter** (only increases), **gauge** (up/down), **histogram** (distribution buckets), summary.
Methods: **RED** (Rate, Errors, Duration) for services; **USE** (Utilization, Saturation, Errors) for resources; the **four golden signals** (latency, traffic, errors, saturation).
```mermaid
sequenceDiagram
    participant App as App /metrics
    participant Prom as Prometheus
    participant AM as Alertmanager
    participant G as Grafana
    participant On as On-call person
    loop every scrape_interval
        Prom->>App: GET /metrics (pull)
        App-->>Prom: text samples
    end
    Prom->>Prom: evaluate alert rules
    Prom->>AM: firing alert
    AM->>On: notification (grouped, routed)
    G->>Prom: PromQL queries for dashboards
```
```yaml
# observability/prometheus.yml   [PROTO]
global:
  scrape_interval: 15s
rule_files:
  - /etc/prometheus/alert-rules.yml
alerting:
  alertmanagers:
    - static_configs: [{ targets: ["alertmanager:9093"] }]
scrape_configs:
  - job_name: myapi
    static_configs: [{ targets: ["api:8000"] }]
  - job_name: node
    static_configs: [{ targets: ["node-exporter:9100"] }]
```
```yaml
# observability/alert-rules.yml   [PROTO]
groups:
  - name: myapi
    rules:
      - alert: ApiDown
        expr: up{job="myapi"} == 0
        for: 1m                          # avoid flapping on a single failed scrape
        labels: { severity: page }
        annotations:
          summary: "myapi is down"
          runbook: "runbooks/api-down.md"
      - alert: HighErrorRate
        expr: |
          sum(rate(http_requests_total{status=~"5.."}[5m]))
            / sum(rate(http_requests_total[5m])) > 0.05
        for: 5m
        labels: { severity: ticket }
        annotations: { summary: "5xx ratio above 5 percent for 5 minutes" }
      - alert: HighLatencyP95
        expr: histogram_quantile(0.95, sum by (le) (rate(http_request_duration_seconds_bucket[5m]))) > 1
        for: 10m
        labels: { severity: ticket }
```
Useful PromQL: `rate(counter[5m])`, `sum by (label)`, `histogram_quantile`, `up`, `increase()`. Dashboards show RED per service and USE per node.
Alerting principles: alert on **symptoms users feel** (error rate, latency, availability), not every cause; every page must be actionable; link a runbook; tune noise ruthlessly (alert fatigue kills reliability).

### 11.4 Tracing concept
```mermaid
flowchart LR
    R["Request trace id=abc"] --> S1["span: gateway 12ms"]
    S1 --> S2["span: api 340ms"]
    S2 --> S3["span: db query 25ms"]
    S2 --> S4["span: LLM call 280ms"]
```
OpenTelemetry provides APIs/SDKs/collector to export traces, metrics, logs. For AI stacks: traces help show where latency sits (retrieval vs model vs tools). ⚠ VERIFY OpenTelemetry Python package names/versions before use (`opentelemetry-sdk`, instrumentation packages).

### 11.5 Health checks recap
Liveness, readiness, startup probes (K8s); Docker/Compose healthcheck; external synthetic monitoring (an outside probe hits a real endpoint end-to-end).

### 11.6 Reliability: SLIs, SLOs, SLAs, error budgets
- **SLI:** measured indicator, e.g. fraction of requests that succeed under 500 ms.
- **SLO:** target for the SLI, e.g. 99.5% over 30 days.
- **SLA:** contractual commitment with consequences.
- **Error budget:** `1 - SLO`. 99.9% over 30 days ≈ 43 minutes of allowed unavailability (30 days × 24 h × 60 min × 0.001 = 43.2 min). 99.5% ≈ 3.6 hours. If the budget is burned, prioritize reliability over features.
Availability math: serial dependencies multiply (0.999 × 0.999 ≈ 0.998); redundancy improves it. Understand single points of failure.

### 11.7 Incident response and RCA
```mermaid
flowchart LR
    D["Detect (alert)"] --> T["Triage and declare severity"]
    T --> M["Mitigate: restore service first (rollback, failover, scale)"]
    M --> I["Investigate cause"]
    I --> R["Resolve and verify"]
    R --> P["Post-incident review (blameless)"]
    P --> A["Action items: tests, alerts, runbooks, design fixes"]
```
Rules: **mitigate before root-causing**; keep a timeline; one incident commander; communicate status. RCA techniques: 5 Whys, timeline reconstruction, change correlation ("what changed?"), fault tree. Blameless postmortem template in Section 17.

### 11.8 Capacity planning
Measure baseline and peak; load test (k6, Locust, wrk ⚠ VERIFY tools) in staging; find the bottleneck (CPU, memory, IO, network, DB connections, GPU); plan headroom; autoscaling cannot fix a database bottleneck.

### 11.9 Backup, recovery, disaster recovery
- **RPO** (how much data can you lose) and **RTO** (how long can you be down) drive design.
- 3-2-1 rule: 3 copies, 2 media types, 1 offsite.
- **A backup is not real until you have restored it.** Schedule restore tests.
- DR tiers: backup/restore → pilot light → warm standby → active-active (cost increases).
- Back up: databases, vector stores, object storage, configs, IaC state, secrets (securely), and *model artifacts if not reproducible*.
```bash
# Postgres logical backup/restore concept [EDU]
docker compose exec -T db pg_dump -U postgres appdb | gzip > backup_$(date +%F).sql.gz
gunzip -c backup_2026-12-08.sql.gz | docker compose exec -T db psql -U postgres appdb
```

### 11.10 Module 7 drills
- **7.A** Latency doubled after deploy. Use metrics, then traces, then logs to localize.
- **7.B** Alert storm at 3 AM from one root cause. Redesign alerts and grouping.
- **7.C** Compute the error budget for a 99.95% SLO and decide if a risky release fits.
- **7.D** Restore a DB backup into a fresh container and verify data integrity.

### 11.11 Checkpoint
1. Counter vs gauge vs histogram: example of each.
2. Why alert on symptoms rather than causes?
3. Difference between RPO and RTO.
4. What is your first action in an incident: root cause or mitigation? Why?

---

## 12. Module 8 — Security and Enterprise Operations

### 12.1 Why it exists
Infrastructure that works but is insecure is a liability, especially when AI systems touch internal code, documents, and employee PCs. FDEs deploy into customer environments with security review, audit requirements, and restricted networks.
Embedded analogy: Functional safety/cybersecurity thinking (ISO 26262 / ISO 21434 mindset, TARA) ↔ threat modeling for infrastructure.

### 12.2 Defense in depth
```mermaid
flowchart TB
    A["Perimeter: firewall, WAF, VPN"] --> B["Network: segmentation, private subnets, NetworkPolicy"]
    B --> C["Host: patched OS, hardened SSH, minimal services"]
    C --> D["Workload: non-root containers, read-only FS, seccomp"]
    D --> E["Application: authn/z, input validation, secrets handling"]
    E --> F["Data: encryption, access controls, backups"]
    F --> G["Monitoring and audit: detect and respond"]
```

### 12.3 Identity and access (IAM, least privilege)
- **Authentication** (who are you) vs **authorization** (what may you do).
- SSO via OIDC/SAML, MFA, short-lived tokens, service accounts for machines.
- RBAC (roles) and ABAC (attributes). Separate human and machine identities.
- Production access: no standing admin; just-in-time elevation with approval and logging; break-glass accounts monitored.
- Least privilege applies to cloud roles, Kubernetes RBAC, CI tokens, database users, and *AI agent tool permissions*.

### 12.4 Network segmentation
```mermaid
flowchart LR
    INT["Internet"] --> DMZ["DMZ: reverse proxy / WAF"]
    DMZ --> APP["App zone: UI, API, agent runtime"]
    APP --> MODEL["Model zone: inference servers (no internet)"]
    APP --> DATA["Data zone: DB, vector store (no direct user access)"]
    ADM["Admin network via VPN or bastion"] -.-> APP
    ADM -.-> MODEL
    ADM -.-> DATA
```
Default deny between zones; explicit allow rules per flow; egress control (an agent runtime with unrestricted internet egress is a data-exfiltration path).

### 12.5 Secrets management
Hierarchy of quality (worst to best): hardcoded in code → in Git → in image → plain env in compose file → file with strict permissions → orchestrator secret with encryption + RBAC → dedicated secret manager (Vault, cloud secret managers) with dynamic, short-lived credentials and audit.
Practices: rotate; scan repos and CI for leaks (gitleaks/trufflehog ⚠ VERIFY); separate secrets per environment; never log secrets; assume leaked secrets are compromised and rotate.
```mermaid
sequenceDiagram
    participant App as Workload
    participant IdP as Platform identity (service account / IAM role)
    participant SM as Secret manager
    App->>IdP: prove identity (short-lived token)
    IdP-->>App: token
    App->>SM: request secret using token
    SM->>SM: check policy, write audit log
    SM-->>App: secret / dynamic credential (TTL)
```

### 12.5.1 TLS and certificates operationally
Inventory certificates; automate renewal (ACME / cert-manager); monitor expiry (alert at 30/14/7 days); private CA for internal services; mTLS for service-to-service in sensitive zones; protect private keys (permissions, HSM/KMS where needed).

### 12.6 Secure remote access
- No public SSH where avoidable; use bastion + MFA, VPN, or identity-aware access proxies/SSM-style sessions.
- Key-based auth only; disable root login; audit login attempts.
- Controlled access to *employee PC resources* (your AI desktop initiative): treat it as a privileged remote-execution capability: explicit user consent, scoped permissions, allow-listed actions, sandboxing, full audit logging, easy kill switch. Details belong to Tracks 7/8; Track 11 supplies the transport, identity, and network controls.

### 12.7 Vulnerability management
Inventory → scan (OS packages, images, dependencies, IaC) → prioritize (exploitability, exposure, data sensitivity) → patch/mitigate → verify. Subscribe to advisories for your stack. Define patch SLAs by severity. Supply chain: pin dependencies, verify signatures where available, use trusted registries/mirrors, produce SBOMs.

### 12.8 Container and Kubernetes security checklist
- Non-root user, `readOnlyRootFilesystem`, drop all capabilities, `allowPrivilegeEscalation: false`, seccomp profile.
- No `privileged`, no `hostPath` to sensitive paths, no Docker socket mounts, no `hostNetwork` without need.
- Pod Security Standards / admission policies (⚠ VERIFY current mechanism), NetworkPolicies default-deny, RBAC least privilege, restrict `kubectl exec`, encrypt Secrets at rest, scan images in CI and at admission, separate namespaces and nodes for sensitive workloads.
- Remember: the `docker` group is root-equivalent on the host.

### 12.9 Audit trails and production access control
What to log: authentication events, privilege use, configuration changes, deployments, secret access, data access to sensitive stores, admin actions, AI tool invocations (who/what/when/inputs summary/outcome). Properties: tamper-resistant (ship off-host), time-synchronized (NTP), retained per policy, searchable, privacy-aware (do not log full prompts containing sensitive data without a policy decision).

### 12.10 Compliance considerations (awareness level)
Frameworks that customers mention: ISO 27001, SOC 2, GDPR (data protection, residency, DPIA), sector rules (automotive: TISAX; ISO/SAE 21434 for vehicle cybersecurity), customer-specific security questionnaires. FDE skill: map your deployment to controls (access control, logging, encryption, backup, change management, vendor management), know where data goes (**especially when prompts leave the organisation boundary to a hosted LLM provider**), and say clearly what you cannot attest. Legal/compliance decisions belong to the customer's compliance owners; you provide technical facts. ⚠ VERIFY current framework requirements with official sources.

### 12.11 Threat modeling (STRIDE quick method)
For each data flow: **S**poofing, **T**ampering, **R**epudiation, **I**nformation disclosure, **D**enial of service, **E**levation of privilege. AI-specific additions: prompt injection through retrieved documents or tool outputs, over-permissioned tools, data leakage across users/tenants in RAG, model/weights tampering, poisoned dependencies, unbounded cost/DoS via long prompts, secrets in prompts/logs.

### 12.12 Module 8 drills
- **8.A** Audit a Compose file: list five security flaws (published DB port, secrets in YAML, root user, `latest` tag, docker.sock mount) and fix them.
- **8.B** Threat-model an example stack "Open WebUI + hosted cloud LLM + internal RAG" with STRIDE; list top 5 risks and mitigations.
- **8.C** A contractor needs temporary production access. Design the approval, scope, expiry, and audit.
- **8.D** Certificate expires Friday night. Design detection and automation so it never reaches that point.

### 12.13 Checkpoint
1. Why is the Docker socket dangerous inside a container?
2. Explain least privilege with a Kubernetes RBAC example.
3. What does defense in depth mean, with three layers for a model server?
4. What would you log for an AI agent that can run tools, and what would you avoid logging?

---

## 13. Module 9 — AI Infrastructure Deployment

> Scope reminder: this module applies M1–M8 to AI workloads. **GPU hardware, inference-engine internals, quantization, batching and optimization are Track 9.** Here: packaging, networking, persistence, security, monitoring, scaling, operations.

### 13.1 Never confuse hosting an agent runtime with hosting the model
```mermaid
flowchart LR
    subgraph RT["Agent runtime (e.g., Hermes, agent frameworks): CPU workload"]
        ORCH["Orchestration, tools, memory, MCP clients"]
    end
    subgraph MODEL["Model serving: GPU or hosted API"]
        H["Hosted API (cloud provider)"]
        O["Open-weight model on own GPUs"]
    end
    ORCH -->|"HTTPS API"| H
    ORCH -->|"internal HTTP API"| O
```
Proprietary hosted models' weights are not available for ordinary self-hosting; they are consumed through supported hosted services. Private deployment applies to **open-weight models whose licences permit your use** (⚠ VERIFY each model's licence and deployment restrictions). The runtime and UI are separate deployable services from the model server.

### 13.2 Reference deployment topology
```mermaid
flowchart TB
    U["Employee browser"] -->|"HTTPS"| RP["Reverse proxy + SSO / auth"]
    RP --> UI["Open WebUI container"]
    UI -->|"OpenAI-style HTTP API"| GW["LLM gateway / router (optional)"]
    UI --> AG["Agent runtime (Hermes ⚠ version TBD)"]
    AG --> GW
    GW -->|"hosted provider API, egress allow-listed"| EXT["Hosted LLM provider"]
    GW -->|"private network"| INF["Inference server container (GPU)"]
    AG --> VDB[("Vector DB / RAG store")]
    AG --> TOOLS["MCP servers / internal tools"]
    UI --> PG[("Postgres: app data")]
    OBS["Prometheus, Grafana, Loki"] -.-> UI
    OBS -.-> GW
    OBS -.-> INF
    OBS -.-> AG
```
This is a **logical** architecture; it is not a prescription. Actual composition depends on what the runtime and front-end versions on your platform support (e.g. Hermes, Open WebUI) ⚠ must be established.

### 13.3 Request flow (chat completion)
```mermaid
sequenceDiagram
    participant E as Employee
    participant P as Reverse proxy
    participant W as Open WebUI
    participant G as Gateway
    participant M as Model server
    E->>P: HTTPS chat message (SSO session)
    P->>W: forward (WebSocket/SSE ready)
    W->>G: POST /v1/chat/completions (stream=true)
    G->>G: authn/z, rate limit, audit log
    G->>M: forward request
    M-->>G: token stream
    G-->>W: token stream
    W-->>P: stream
    P-->>E: tokens appear progressively
```

### 13.4 Deploying Open WebUI (Compose sketch) [PROTO, ⚠ VERIFY everything]
```yaml
# ai-stack/compose.yaml  -- ⚠ Image names, ports, env var names, and data paths below are from
# general knowledge and MUST be verified against the Open WebUI documentation for your version.
services:
  webui:
    image: ghcr.io/open-webui/open-webui:main        # ⚠ pin a tested release tag; avoid "main" in production
    ports:
      - "127.0.0.1:3000:8080"                        # container port ⚠ VERIFY; expose via proxy, not directly
    environment:
      OPENAI_API_BASE_URL: "http://gateway:4000/v1"  # ⚠ VERIFY variable names
      OPENAI_API_KEY_FILE: "..."                     # ⚠ prefer secrets mechanism supported by the version
      WEBUI_AUTH: "true"
    volumes:
      - webui_data:/app/backend/data                 # ⚠ VERIFY persistent data path
    depends_on: [gateway]
    restart: unless-stopped
    networks: [front, back]

  gateway:                                           # placeholder for an OpenAI-compatible gateway/router
    image: <your-gateway-image>                      # ⚠ choose and verify (e.g., LiteLLM-style proxy) in Track 7/9
    networks: [back]
    restart: unless-stopped

  inference:
    image: <your-inference-server-image>             # Track 9 decides engine (vLLM, TGI, llama.cpp server, etc.) ⚠ VERIFY
    # GPU reservation (Compose spec; needs NVIDIA drivers + NVIDIA Container Toolkit on the host) ⚠ VERIFY syntax
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    volumes:
      - model_store:/models:ro                       # persistent model storage, read-only for the server
    networks: [back]                                 # NOT on the public/front network
    restart: unless-stopped

networks:
  front: {}                                          # proxy + UI
  back:
    internal: true                                   # no external routing: models/gateway cannot reach the internet
                                                     # (hosted-provider egress requires a separate controlled path ⚠ design decision)

volumes:
  webui_data: {}
  model_store: {}
```
Design notes: the gateway needing internet to reach a hosted provider conflicts with an `internal: true` network; solve by putting the gateway on a second network with allow-listed egress (proxy) while the inference server stays internal.

### 13.5 GPU access in containers (infrastructure view)
```mermaid
flowchart TB
    APP["Container: inference server"] --> CTK["NVIDIA Container Toolkit (runtime hook)"]
    CTK --> DRV["Host NVIDIA driver + kernel modules"]
    DRV --> GPU["GPU hardware"]
    NOTE["CUDA libs in the image must be compatible with the host driver"]
```
Checklist:

1. Host has a supported NVIDIA driver (`nvidia-smi` works on the host).
2. NVIDIA Container Toolkit installed and configured for your container runtime ⚠ VERIFY official instructions.
3. Run test: `docker run --rm --gpus all <cuda-base-image> nvidia-smi` ⚠ VERIFY image/tag.
4. Kubernetes: NVIDIA device plugin (DaemonSet) exposes `nvidia.com/gpu` as a schedulable resource; pods request it under `resources.limits` ⚠ VERIFY; GPUs are not shared fractionally by default (time-slicing/MIG are Track 9 topics).
Troubleshooting: `nvidia-smi` fails on host → driver problem; works on host but not in container → toolkit/runtime config; driver/CUDA mismatch → check compatibility matrix; out of memory → Track 9 (model size vs VRAM).

### 13.6 Persistent model storage
Models are large files: store on a dedicated volume or object store, **not** inside the image; mount read-only to the serving container; pre-download in a controlled job (Kubernetes Job / init step) rather than at every pod start; cache locally per node to avoid repeated multi-GB pulls; verify checksums; record licence and provenance next to the artifact; back up if not reproducible; plan disk capacity and IO throughput (cold start time = load time).
```mermaid
flowchart LR
    SRC["Model source (internal mirror / approved hub)"] --> JOB["Download + verify job"]
    JOB --> VOL[("Persistent model volume")]
    VOL -->|"read-only mount"| INF["Inference pods"]
```
Restricted/air-gapped environments: internal mirror or offline transfer with integrity verification.

### 13.7 Private model-serving networks and API endpoints
- Inference endpoints are **internal-only**; users reach the system through the UI/gateway.
- Authenticate service-to-service (API keys from a secret manager, mTLS, or network policy plus identity).
- Rate limits and quotas per user/team at the gateway; request size limits; timeouts sized for long generations; streaming-compatible proxies.
- Health endpoints for readiness: a model server is "alive" long before it is "ready" (model loading takes time → use a **startup probe** and long initial delay).
- Version your API contract: clients depend on an OpenAI-style interface; changes must be tested in staging.

### 13.8 Monitoring GPU and CPU resources
| Layer | Signals | Tooling (⚠ VERIFY) |
|---|---|---|
| Host | CPU, memory, disk, network | node_exporter |
| GPU | utilization, memory used, temperature, power, ECC errors | NVIDIA DCGM exporter or `nvidia-smi` |
| Containers | per-container CPU/mem | cAdvisor, kubelet metrics |
| Inference service | requests/s, latency, queue depth, tokens/s, errors | metrics the engine exposes ⚠ varies by engine |
| Gateway | per-user/model usage, error rates, cost | gateway metrics and logs |
| Business | tokens consumed, cost per team, user satisfaction | dashboards |
Example alerts: GPU memory near capacity, GPU temperature, inference queue growing, p95 latency, error rate, model server not ready, disk filling with models/logs.

### 13.9 Scaling AI services
- Stateless parts (UI, gateway, agent runtime workers): scale horizontally behind a load balancer.
- GPU inference scaling is lumpy and expensive: scaling unit is a GPU/node; cold start is slow (model load); autoscale on queue depth/latency rather than CPU; keep minimum warm replicas; route by model.
- Capacity planning needs measured tokens/s per GPU under realistic load (Track 9 supplies the engine-level knowledge; Track 11 supplies load-test practice and autoscaling mechanics).
- Hybrid fallback: route to a hosted provider when private capacity is exhausted, subject to data-classification policy.

### 13.10 Hybrid cloud and on-premises operations
```mermaid
flowchart LR
    subgraph ONP["On-premises datacenter"]
        GPU["Company GPU servers"]
        DATA["Sensitive data stores"]
    end
    subgraph CLD["Cloud"]
        CUI["UI / gateway / observability"]
        EXTLLM["Hosted LLM API"]
    end
    ONP <-->|"site-to-site VPN / private link"| CLD
    EMP["Employees"] --> CUI
    CUI --> GPU
    CUI --> EXTLLM
```
Key concerns: latency and bandwidth across the link, data residency/classification rules (what may leave the organisation), consistent identity across both sides, unified monitoring, one deployment pipeline that can target both, DR across sites, and offline behavior when the link fails.

### 13.11 Data-classification-aware routing (decision aid)
```mermaid
flowchart TD
    Q["Request arrives"] --> C{"Data classification"}
    C -->|"public / low"| H["May use hosted provider"]
    C -->|"internal"| P{"Policy allows hosted provider under contract?"}
    P -->|"yes"| H
    P -->|"no"| L["Route to private model"]
    C -->|"restricted / customer code / export-controlled"| L
    H --> A["Log decision + audit"]
    L --> A
```
The policy itself is a Track 7/customer decision; infrastructure must be able to *enforce and audit* it.

### 13.12 Module 9 drills
- **9.A** Inference container starts but is `Running, not Ready` for 4 minutes. Explain model loading and adjust probes.
- **9.B** `docker run --gpus all` fails: walk the checklist.
- **9.C** Users report chat "hangs, then dumps everything." Find the proxy buffering/timeouts.
- **9.D** Design the network policy so that only the gateway can reach the inference server.
- **9.E** Disk fills overnight on the GPU host. Candidates: model cache duplication, logs, container layers, checkpoints.

### 13.13 Checkpoint
1. Why must the model-serving container not be on a public network?
2. What differs between liveness and readiness for a model server?
3. Which parts of the stack scale horizontally cheaply and which do not?
4. Where does an agent runtime run versus the model, and why does that distinction matter for security?

---

## 14. Practical Projects 1–10 (specs and acceptance criteria)

Each project: **Goal · Inputs · Steps · Acceptance criteria · Evidence to keep · Stretch.** Keep evidence in `runbooks/` and the repo (screenshots, command logs, README).

### Project 1 — Install and administer a Linux server
- **Goal:** Build a hardened Ubuntu Server VM from scratch.
- **Steps:** install; create non-root admin user; SSH key login; disable password and root login; ufw default-deny with 22/80/443; unattended security updates ⚠ VERIFY; configure time sync; create a service account; write a bash health-check; schedule it via systemd timer or cron; set up log inspection with `journalctl`.
- **Acceptance:** password SSH rejected; `ss -tlnp` shows only intended listeners; health script returns proper exit codes; documented in a runbook.
- **Stretch:** `systemd-analyze security` score improvement; fail2ban or rate limiting.

### Project 2 — Deploy a Python API on Linux
- **Goal:** Run the sample API as a systemd service behind localhost.
- **Steps:** copy `app/`, create venv, install deps, create `myapi` system user, env file with 640 perms, unit file (Section 5.10), enable/start, verify `/healthz`, read logs, simulate crash (`kill -9`) and verify auto-restart.
- **Acceptance:** survives reboot; restarts within seconds after kill; runs unprivileged; logs visible in journal.
- **Stretch:** hardening directives; log rotation behavior understanding.

### Project 3 — Containerize the application
- **Goal:** Multi-stage, non-root image.
- **Steps:** write `Dockerfile` and `.dockerignore`; build; run; compare size to naive build; inspect layers; test graceful stop (`docker stop` time should be fast).
- **Acceptance:** image runs as non-root (`docker exec id`); no secrets in layers (`docker history`); port reachable; size documented.
- **Stretch:** scan the image and fix findings; pin base image by digest.

### Project 4 — Multi-container application with Compose
- **Goal:** `api + db (+ proxy)` with health-based startup.
- **Steps:** write `compose.yaml` (Section 7.12); named volume; DB password via secret file; verify persistence across `down`/`up`; verify DB is not published to host; practice `down -v` consequences on a throwaway stack.
- **Acceptance:** restart data persists; `api` reaches DB by service name; DB unreachable from outside; healthchecks green.
- **Stretch:** add a one-shot migration service.

### Project 5 — Networking and reverse-proxy access
- **Goal:** HTTPS entry point with host-based/path routing.
- **Steps:** self-signed cert (lab) or real domain + automatic HTTPS; Nginx/Caddy/Traefik config (Section 6.10); redirect 80→443; forwarded headers; streaming endpoint without buffering; test with `curl -v`, `openssl s_client`.
- **Acceptance:** TLS verified; `/api` routes to API; WebSocket/streaming works; you can explain each hop with captured evidence.
- **Stretch:** rate limiting; basic auth or OIDC proxy; compare two proxies.

### Project 6 — CI/CD pipeline
- **Goal:** Commit → test → build → push → deploy to staging → smoke test → manual approval → production-like deploy → rollback.
- **Steps:** Section 9.6 workflow; branch protection; image tagged by SHA; deploy via SSH+Compose; rollback job by tag; failing-test demo.
- **Acceptance:** a failing test blocks deployment; a bad release is rolled back using a documented procedure; no secrets in logs.
- **Stretch:** image scanning gate; environment-protection approvals; GitOps trial.

### Project 7 — Deploy to a cloud environment
- **Goal:** Same app on a cloud VM (and conceptually on a managed container service).
- **Steps:** choose provider after conceptual study (Section 8.5); budget alert; Terraform for network + security group + VM (+ outputs); VM bootstrap installs Docker; deploy via the Project 6 pipeline; DNS record; TLS.
- **Acceptance:** `terraform destroy` cleans everything; no public SSH to the world (restricted CIDR or SSM-style access); tags and budget present; cost estimate recorded.
- **Stretch:** remote state with locking; private subnet + bastion pattern.

### Project 8 — Monitoring, logging, alerting
- **Goal:** Prometheus + Grafana + Alertmanager (+ Loki) on the stack.
- **Steps:** Section 11.3 configs; node_exporter; dashboard with RED + USE; alert rules; inject failure (kill API, add latency, fill disk) and watch alerts fire; write runbooks.
- **Acceptance:** an injected fault triggers a meaningful alert with a runbook link; dashboard shows request rate/errors/latency.
- **Stretch:** OpenTelemetry tracing across proxy → API → DB.

### Project 9 — AI application stack
- **Goal:** Frontend (Open WebUI) + backend (your API or agent runtime) + database + model-serving endpoint.
- **Steps:** Section 13.4 (verify every detail); start with a **CPU-friendly small open-weight model** or a hosted API as the model endpoint if no GPU; internal-only model network; persistent model/data volumes; proxy with streaming; monitoring; backup of UI data; document the data flow and what leaves the network.
- **Acceptance:** chat works end to end with streaming; model endpoint not reachable from outside; restart persistence; monitoring shows request metrics; written data-flow diagram.
- **Stretch:** GPU path (Section 13.5), model-routing gateway, Kubernetes version.

### Project 10 — Secure deployment architecture for an enterprise customer (design deliverable)
- **Goal:** A design document (this is the bridge to Track 12).
- **Scenario seed:** an automotive supplier wants private AI over engineering documents and Jira, with a restricted network and a security review.
- **Deliverables:** requirements assumptions and open questions; environment assessment checklist; architecture diagram (zones, flows); IAM/RBAC model; secrets and TLS plan; network segmentation; hosted vs private routing policy; observability; backup/DR (RPO/RTO); CI/CD and change control; threat model (STRIDE + AI risks); phased rollout and acceptance tests; operations runbook outline; risks and trade-offs.
- **Acceptance:** each decision has a stated alternative and a reason; every data flow is authenticated, encrypted, and logged; clear separation of verified facts from assumptions.

### Project dependency summary
```mermaid
flowchart LR
    P1["P1 Linux server"] --> P2["P2 API on Linux"] --> P3["P3 Docker"] --> P4["P4 Compose"] --> P5["P5 Proxy and network"]
    P5 --> P6["P6 CI/CD"] --> P7["P7 Cloud"] --> P8["P8 Monitoring"] --> P9["P9 AI stack"] --> P10["P10 Secure architecture"]
```

---

## 15. Troubleshooting Playbook and Drills

### 15.1 Universal method
```mermaid
flowchart LR
    A["1 Define the symptom precisely"] --> B["2 What changed recently?"]
    B --> C["3 Form hypotheses, rank by likelihood and cost to test"]
    C --> D["4 Test ONE thing at a time, record results"]
    D --> E["5 Fix, verify, add monitoring or test"]
    E --> F["6 Write it down (runbook / postmortem)"]
    D -->|"not confirmed"| C
```
Rules: **reproduce first**, change one variable, read the actual error message, bisect the system (client ↔ proxy ↔ app ↔ DB), distrust assumptions ("it's the network" is a hypothesis), never debug blindly in production without a rollback path.

### 15.2 Failure pattern table
| Symptom | Likely causes | First commands |
|---|---|---|
| Connection refused | not listening, wrong port, bind to 127.0.0.1 | `ss -tlnp`, `docker ps`, `kubectl get svc,ep` |
| Connection timeout | firewall/SG, routing, wrong IP, VPN down | `nc -vz`, `traceroute`, check SG/NACL/ufw |
| 502 Bad Gateway | upstream down/wrong port/crashing | proxy error log, `curl` upstream directly |
| 504 Gateway Timeout | upstream slow, proxy timeout too short | upstream latency, `proxy_read_timeout` |
| 401/403 | missing/expired token, RBAC, wrong audience | headers, token expiry, IAM/RBAC rules |
| Certificate errors | expired, wrong SAN, missing chain, untrusted CA | `openssl s_client`, `x509 -dates` |
| Works by IP, not by name | DNS, split-horizon, `/etc/hosts` | `dig`, `resolvectl`, `getent hosts` |
| Container exits at start | missing env, bad cmd, perms | `docker logs`, `inspect` exit code |
| OOMKilled / exit 137 | memory limit too low or leak | `docker inspect`, `dmesg`, `kubectl describe` |
| ImagePullBackOff | tag typo, auth, egress, rate limit | `kubectl describe pod`, registry login |
| Pending pod | no capacity, taints, PVC unbound | `kubectl describe pod`, `get pvc` |
| Disk full | logs, images, volumes, models | `df -h`, `df -i`, `du`, `docker system df` |
| High load, low CPU | IO wait, locks, network | `vmstat`, `iostat`, `D` state processes |
| Slow responses | DB, downstream, GC, CPU throttling, GPU queue | metrics, traces, `top`, DB slow log |
| Intermittent failures | one bad replica, DNS caching, flapping health | per-instance metrics, endpoints list |
| GPU not visible in container | driver/toolkit/runtime config | `nvidia-smi` host vs container |
| Streaming not working | proxy buffering, gzip, timeouts, SSE headers | proxy config, `curl -N` |

### 15.3 Incident drill format (use in chat)
I (the mentor) give you a symptom and logs/outputs on request; you must ask for the commands you would run, state hypotheses, and narrow down. Scoring: correctness of diagnosis, order efficiency, risk awareness (no destructive guesses), and quality of the fix + prevention.

### 15.4 Runbook template
```markdown
# Runbook: <alert or failure name>
- Impact: who/what is affected
- Detection: alert/dashboard link
- Immediate mitigation: step-by-step (rollback, restart, failover)
- Diagnosis: commands and what each result means
- Escalation: who, when
- Resolution verification: checks proving recovery
- Follow-up: ticket/postmortem links
```

---

## 16. Official Documentation Sources and Tools/Libraries Index

### 16.1 Where to verify (use official docs; check versions before relying on this file)
| Area | Source (verify the URL is current) |
|---|---|
| Linux man pages | man7.org / `man` on the host |
| systemd | freedesktop.org/software/systemd/man or systemd.io |
| Networking RFCs | rfc-editor.org (TCP 9293, HTTP 9110, TLS 1.3 8446, DNS 1034/1035, private ranges 1918) |
| Docker, Compose | docs.docker.com |
| Open Container Initiative | opencontainers.org |
| Kubernetes | kubernetes.io/docs |
| Terraform | developer.hashicorp.com/terraform |
| GitHub Actions | docs.github.com/actions |
| Prometheus / Alertmanager | prometheus.io/docs |
| Grafana / Loki | grafana.com/docs |
| OpenTelemetry | opentelemetry.io/docs |
| Nginx / Caddy / Traefik | nginx.org/en/docs, caddyserver.com/docs, doc.traefik.io |
| AWS / Azure / GCP | docs.aws.amazon.com, learn.microsoft.com/azure, cloud.google.com/docs |
| NVIDIA Container Toolkit | docs.nvidia.com (Container Toolkit section) |
| Open WebUI | official project documentation for the **exact version your platform uses** |
| Hermes | **establish the exact implementation and version first** |
| Security | OWASP, CIS Benchmarks, NIST publications |

Do not use this file as proof of a version-specific behavior. When a conclusion depends on a version, state it with the source and date (project rule: separate confirmed facts from interpretation).

### 16.2 Tools index (by purpose)
| Purpose | Tools |
|---|---|
| Linux admin | coreutils, systemd, journald, ufw/nftables, rsync, tmux, htop, sysstat, strace, lsof |
| Network diagnostics | curl, dig, ss, ip, nc, traceroute/mtr, tcpdump, openssl, nmap |
| Containers | Docker Engine, Docker Compose plugin, Podman (alternative), containerd, buildx |
| Image security | Trivy, Grype, Syft (SBOM), Cosign (signing), Hadolint (Dockerfile lint) ⚠ VERIFY |
| Kubernetes | kubectl, kind/minikube/k3d/k3s, Helm, Kustomize, k9s, metrics-server, Ingress controller, cert-manager |
| IaC/config | Terraform (or OpenTofu), Ansible, Packer (concept) |
| CI/CD | GitHub Actions, GitLab CI, Jenkins |
| Observability | Prometheus, Alertmanager, Grafana, Loki, Tempo/Jaeger, OpenTelemetry Collector, node_exporter, cAdvisor, NVIDIA DCGM exporter |
| Secrets | Vault, cloud secret managers, SOPS (concept), gitleaks/trufflehog |
| Load testing | k6, Locust, wrk |
| Proxies/gateways | Nginx, Caddy, Traefik, HAProxy; LLM gateways (Track 7/9 choice) |
| VPN/access | WireGuard, OpenVPN, bastion, cloud-native session managers |

### 16.3 Python libraries used in the labs
| Library | Role |
|---|---|
| fastapi, uvicorn | sample web API and ASGI server |
| prometheus-client | expose metrics |
| pytest, httpx | tests (TestClient relies on httpx in current FastAPI/Starlette versions ⚠ VERIFY) |
| psycopg or SQLAlchemy | database access (introduced via Track 10) |
| python-dotenv (optional) | local env loading (not for production secrets) |
| opentelemetry-* (optional) | tracing ⚠ VERIFY package set |
| structlog or python-json-logger (optional) | structured logging |

### 16.4 Host packages (Ubuntu example)
`curl wget git vim jq tmux htop net-tools dnsutils iproute2 iputils-ping traceroute tcpdump nmap openssl ca-certificates unzip lsof strace sysstat ufw nginx` plus Docker Engine + Compose plugin from official docs.

---

## 17. Progress Tracker, Assessment Bank, Resume Prompt, Handoff Templates

### 17.1 Track 11 progress record (update after each session)
```markdown
## Track 11 Progress
- Current module/topic:
- Modules completed:
- Demonstrated competencies (with evidence):
- Remaining gaps:
- Exercises/projects completed:
- Assessment results (date, topic, result):
- Decisions made (e.g., primary cloud platform and why):
- Next recommended subject:
```

| Module | Status | Gate passed | Project(s) | Notes |
|---|---|---|---|---|
| M1 Linux | not started | G1 ☐ | P1, P2 | |
| M2 Networking | not started | G2 ☐ | P5 (partial) | |
| M3 Containers | not started | G3 ☐ | P3, P4 | |
| M4 Cloud | not started | — | P7 | Primary platform: TBD |
| M5 CI/CD + IaC | not started | G4 ☐ | P6, P7 | |
| M6 Kubernetes | not started | G5 ☐ before / G6 after M7 | (K8s lab) | |
| M7 Observability | not started | G6 ☐ | P8 | |
| M8 Security | not started | — | P10 (partial) | |
| M9 AI infrastructure | not started | G7 ☐ | P9, P10 | |

### 17.2 Assessment bank (use as self-quiz or ask me to run them one at a time)
**Linux:** What happens between typing `python app.py` and the first line of output (fork/exec/loader)? Why can a full disk occur with free space shown? What does exit code 143 mean?
**Networking:** Walk through everything that happens when a browser opens `https://llm.corp`. Why does `ping` working not prove the app works? Design a subnet plan for 3 tiers across 2 availability zones.
**Containers:** Why does `docker stop` take 10 seconds for some images? (PID 1 and signal handling.) How would you shrink and harden this image? Why does editing a Dockerfile's first lines slow every build?
**Cloud:** Compare VM+Compose vs managed Kubernetes for a 5-person team with one service. What is wrong with an `0.0.0.0/0` rule on port 22?
**CI/CD:** Design the pipeline and rollback for a service with a database migration. What goes in staging vs production configuration?
**Kubernetes:** Why can a Deployment with 3 replicas still have downtime during update? How do requests/limits affect scheduling vs killing?
**Observability:** Design three alerts for an LLM chat service. Compute the error budget for 99.9%.
**Security:** Threat-model a tool-executing agent on an employee PC. List five controls.
**AI infra:** Explain why a model server needs a startup probe. Draw the network for private model serving.

### 17.3 Resume prompt (paste into a new chat to continue)
```text
I am continuing Track 11 (Cloud, DevOps & Deployment Engineering) of my AI Systems
Engineering & FDE program. Use the attached Master Reference as the plan.
Current status: <paste Progress Record from Section 17.1>.
Rules: teach one subject at a time, assess before advancing, one question at a time,
verify current docs for version-specific claims, separate confirmed facts from
assumptions, concise and direct feedback without flattery, English only.
Continue with: <module/topic>.
```

### 17.4 Handoff templates to other tracks
```markdown
## Track 11 → Track 9 handoff
Completed: <containers, networking, GPU-in-container checklist, monitoring baseline>
Open questions for T9: <GPU selection, inference engine, quantization, batching>
Infra constraints discovered: <network zones, storage, driver versions>

## Track 11 → Track 12 handoff
Capabilities proven: <list with evidence>
Environment assessment checklist (reusable): <Section 14, Project 10>
Customer-risk lessons: <proxy/TLS inspection, egress limits, access control>

## Track 11 → Track 7 handoff
Deployment architecture patterns, SLO/DR templates, audit requirements, segmentation model.

## Track 11 → Track 4 handoff
Deployment facts for your platform's chat front end and agent runtime (only confirmed ones), persistence/proxy/streaming lessons.
```
Note: handoffs are text you copy; no external file or chat is updated automatically.

### 17.5 Blameless postmortem template
```markdown
# Postmortem: <title>   Date: <>   Severity: <>
## Summary
## Impact (users, duration, data)
## Timeline (UTC)
## Root cause(s) and contributing factors
## What went well / what went badly / where we got lucky
## Detection and response analysis (time to detect, time to mitigate)
## Action items (owner, due date, type: prevent / detect / mitigate)
```

---

## 18. Glossary and Cheat Sheets

### 18.1 Glossary (short)
| Term | Meaning |
|---|---|
| cgroup | kernel feature limiting resource usage of process groups |
| namespace | kernel feature isolating what a process can see |
| OCI | Open Container Initiative specs for images and runtimes |
| Image / container | read-only template / running instance |
| Registry | storage and distribution service for images |
| Digest | immutable content hash of an image |
| CIDR | notation for IP ranges (`10.0.0.0/16`) |
| SNI | TLS extension carrying the requested hostname |
| mTLS | mutual TLS: both sides authenticate with certificates |
| Reverse proxy | server in front of apps forwarding client requests |
| Ingress | Kubernetes HTTP entry routing |
| CNI / CSI | Kubernetes network / storage plugin interfaces |
| Idempotent | repeating the operation yields the same result |
| IaC | infrastructure as code |
| Drift | real infrastructure differs from the code/state |
| SLI / SLO / SLA | indicator / objective / agreement |
| RPO / RTO | tolerable data loss / tolerable downtime |
| Blast radius | amount of damage a failure or compromise can cause |
| Bastion | hardened jump host for administrative access |
| RBAC | role-based access control |
| SBOM | software bill of materials |
| MCP | Model Context Protocol (tool/context integration for agents; Track 3/4 topic) |
| Inference | running a trained model to produce outputs |

### 18.2 Command cheat sheet
```bash
# --- Linux triage ---
systemctl status <svc>; journalctl -u <svc> -n 100 --no-pager; ss -tlnp; df -h; df -i; free -h; uptime; dmesg -T | tail
# --- Network ladder ---
dig <name>; nc -vz <host> <port>; curl -v <url>; openssl s_client -connect <host>:443 -servername <host>
# --- Docker ---
docker ps -a; docker logs -f <c>; docker exec -it <c> sh; docker inspect <c>; docker stats; docker compose ps/logs/up -d/down
# --- Kubernetes ---
kubectl config current-context; kubectl get pods -A; kubectl describe pod <p>; kubectl logs <p> --previous; kubectl get events --sort-by=.lastTimestamp; kubectl rollout undo deploy/<d>
# --- Terraform ---
terraform fmt; terraform validate; terraform plan; terraform apply; terraform destroy
# --- GPU (host) ---
nvidia-smi; nvidia-smi -l 2
```

### 18.3 Port cheat sheet (common defaults; always verify your own config)
SSH 22 · HTTP 80 · HTTPS 443 · PostgreSQL 5432 · Redis 6379 · Prometheus 9090 · Alertmanager 9093 · node_exporter 9100 · Grafana 3000 · Kubernetes API 6443 · DNS 53 (UDP/TCP) · NTP 123/UDP.

### 18.4 Decision aids
```mermaid
flowchart TD
    A["Need to run a service"] --> B{"One host enough? Small team?"}
    B -->|"yes"| C["VM + Docker Compose + CI/CD + monitoring"]
    B -->|"no: multi-node, HA, many services"| D{"Team can operate Kubernetes?"}
    D -->|"yes"| E["Kubernetes (self-managed or managed)"]
    D -->|"no"| F["Managed container/PaaS service"]
    C --> G{"Need GPU inference?"}
    E --> G
    F --> G
    G -->|"yes"| H["GPU nodes + toolkit/device plugin (Track 9 for sizing)"]
    G -->|"no: hosted API"| I["Gateway + egress control + audit"]
```

---

## 19. Embedded/Automotive Analogy Map

| Track 11 concept | Your existing mental model | Where the analogy breaks |
|---|---|---|
| Kernel vs user space, syscalls | privileged OS/MCAL vs application SWC, OS services | Linux is general-purpose, not deterministic RTOS |
| Process scheduling, cgroups | OSEK/AUTOSAR OS tasks, timing protection | CFS fairness vs fixed-priority determinism |
| systemd units and ordering | EcuM/BswM startup, mode management | dynamic dependencies; restart policies |
| Restart on failure, health checks | WdgM/watchdog, E2E supervision | restart is cheap for stateless services |
| Network layers, encapsulation | ComStack: signals → I-PDU → L-PDU, CanIf/PduR | internet is unreliable and open; no fixed schedule |
| DoIP/Ethernet diagnostics | TCP/IP, ports, sessions | enterprise needs TLS/auth everywhere |
| Dockerfile reproducible build | pinned toolchain and baseline builds | images also ship runtime user-space |
| CI/CD pipeline | build, GTest, static analysis (Parasoft), release baseline | continuous cadence vs release trains |
| Terraform declarative config | ARXML configuration + generators | state drift is a unique operational problem |
| Observability | DLT logging, trace/TRACE32, DTCs | high-cardinality, sampled, remote data |
| Security zones, least privilege | ISO 21434 / TARA, domain segmentation, secure boot | different attack surface and tooling |
| Release rollback | ECU flash rollback / A-B partitions | cloud rollback is routine, must be automated |
| SLOs and error budgets | functional-safety targets and FIT-rate mindset | SLOs are probabilistic service goals, not safety integrity levels |

Use these analogies to learn faster; do not let them hide the differences. When an analogy fails, the mentor will say so.

---

## Appendix A — Session plan in this chat (suggested)
1. Assessment (Linux triage question already posed in chat).
2. M1 in 2–3 sessions: boot/processes/permissions → systemd/logs/SSH → scripting/monitoring + Project 1–2.
3. M2 in 2–3 sessions: addressing/TCP/DNS → HTTP/TLS → proxy/firewall/troubleshooting ladder.
4. M3 in 3 sessions: container internals → Dockerfile/volumes/networks → Compose/security/debugging.
5. M4 (conceptual) then provider decision; M5 CI/CD + Terraform; gate; M6 Kubernetes; M7; M8; M9; Project 10.

## Appendix B — Time-saving tips for limited sessions
- Paste only the *relevant module* plus your progress record when resuming.
- Ask for one drill at a time; answer in short commands rather than essays.
- Keep a lab log: command → output → conclusion. It doubles as portfolio evidence.
- When a session ends mid-topic, write the "Next recommended subject" line before closing.

## Appendix C — Portfolio and FDE evidence
Keep a clear separation: **simulated/lab projects** versus **real employer or customer work.** Describe lab projects honestly as lab/simulated. Strong artifacts: the repo with CI/CD and IaC, runbooks, architecture diagrams with trade-off notes, the Project 10 design document, incident drill write-ups.

*End of Track 11 Master Reference.*
