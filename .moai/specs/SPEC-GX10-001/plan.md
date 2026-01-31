# Implementation Plan: SPEC-GX10-001

## Metadata

- **SPEC ID**: SPEC-GX10-001
- **Plan Version**: 1.3.0
- **Last Updated**: 2025-01-31
- **Approach**: Four-phase optimization (Phase 0: DGX OS Setup, Phases 1-3: Implementation)
- **Architecture**: ARM v9.2-A with 128GB unified memory (NVLink-C2C), CUDA 13

---

## Phase 0: Infrastructure Setup (Prerequisite)

**Duration**: Week 1
**Priority**: Critical (all subsequent work depends on this phase)

### Milestone 0.1: DGX OS Installation

**Tasks**:
1. Install NVIDIA DGX OS (Ubuntu 24.04 LTS-based) on ASUS GX10
2. Verify system boot and DGX Dashboard access
3. Confirm 128GB unified memory recognition
4. Verify pre-installed AI software stack (CUDA 13, PyTorch, TensorFlow, JAX, TensorRT)
5. Confirm memory bandwidth: 273 GB/s (shared CPU-GPU)
6. Confirm NVLink-C2C: 5x bandwidth of PCIe Gen 5
7. Perform initial DGX OS configuration

**Technical Approach**:
- DGX OS is Ubuntu 24.04 LTS-based with NVIDIA optimizations
- Verify DGX Dashboard accessibility
- Confirm unified memory configuration (CPU-GPU via NVLink-C2G)
- Check pre-installed versions: CUDA 13, PyTorch, TensorFlow, JAX
- Verify memory bandwidth and NVLink-C2C specifications
- Configure automatic updates
- Set up firewall rules

**Success Criteria**:
- DGX OS installed and bootable
- DGX Dashboard accessible
- 128GB unified memory recognized
- CUDA 13 verified with `nvcc --version`
- Pre-installed AI stack verified
- Memory bandwidth confirmed at 273 GB/s
- NVLink-C2C specifications confirmed
- System updates installed
- Network connectivity established

**Dependencies**:
- ASUS GX10 hardware available
- DGX OS installation media prepared

### Milestone 0.2: Additional Development Tools

**Tasks**:
1. Verify Docker and Docker Compose installation (likely pre-installed on DGX OS)
2. Verify GPU container support with NVIDIA Container Toolkit (pre-installed)
3. Install Node.js 20+ via nvm
4. Install Claude Code CLI via npm
5. Install Git and configure user identity
6. Generate SSH keys for GitHub
7. Clone mcp-agent-server repository

**Technical Approach**:
- DGX OS includes Docker support (verify installation)
- NVIDIA Container Toolkit pre-installed on DGX OS
- Test GPU Docker with: `docker run --rm --gpus all --platform linux/arm64 nvidia/cuda:12.0-base-ubuntu22.04 nvidia-smi`
- Use `nvm` for Node.js version management
- Install Claude Code CLI: `npm install -g @anthropic-ai/claude-code`
- Configure Git with `git config --global`
- IMPORTANT: Always specify `--platform linux/arm64` for Docker containers

**Success Criteria**:
- Docker and Docker Compose run without errors
- GPU pass-through works with `--gpus all` flag
- ARM64 platform specification verified
- Node.js 20+ available in PATH
- Claude Code CLI installed successfully
- Git configured with user identity
- SSH keys added to GitHub account
- Repository cloned successfully

**Dependencies**:
- Milestone 0.1 (DGX OS installed)
- GitHub account available
- Internet connection

### Milestone 0.3: User Environment Setup

**Tasks**:
1. Install Zsh and Oh My Zsh framework
2. Configure shell environment for productivity
3. Set up Tailscale for VPN access
4. Configure Cloudflare Tunnel (optional)
5. Install system monitoring tools (htop, nvtop)
6. Configure user environment variables

**Technical Approach**:
- Install Zsh and Oh My Zsh: `sh -c "$(curl -fsSL https://raw.github.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"`
- Install Tailscale: Add repository, install, authenticate
- Configure Cloudflare Tunnel with `cloudflared` (if needed)
- Install `htop` and `nvtop` via apt
- Create `.env` file for project configuration
- Document environment setup

**Success Criteria**:
- Zsh with Oh My Zsh configured
- Tailscale connected and VPN working
- Cloudflare Tunnel configured (if applicable)
- Monitoring tools installed and working
- Environment variables documented

**Dependencies**:
- Milestone 0.1 (DGX OS installed)
- Tailscale account available
- Cloudflare account (optional)

### Milestone 0.4: GLM Deployment Preparation

**Tasks**:
1. Install Ollama ARM64 official version: `curl -fsSL https://ollama.com/install.sh | sh`
2. Pull GLM 4.7 model: `ollama pull glm-4.7`
3. Test inference: `ollama run glm-4.7 "Write hello world in Python"`
4. Verify ARM64 compatibility: `docker run --rm --platform linux/arm64 ollama/ollama ollama --version`
5. Test GPU acceleration with Ollama
6. Benchmark 128GB unified memory performance
7. Verify NVLink-C2C CPU-GPU memory sharing (273 GB/s)
8. Test Docker GPU pass-through: `docker run --rm --gpus all ollama/ollama ollama run glm-4.7 "test"`
9. Test NGC container access: `docker pull nvcr.io/nvidia/pytorch:24.01-py3`
10. Document Ollama ARM64 setup for DGX OS

**Technical Approach**:
- Use Ollama ARM64 official version (NOT vLLM - partial ARM64 support, known issues #16617, #30865)
- Install Ollama: `curl -fsSL https://ollama.com/install.sh | sh`
- Pull GLM 4.7: `ollama pull glm-4.7`
- Verify GPU utilization with `nvtop`
- Test concurrent GLM instances to utilize full 128GB
- Benchmark inference performance with GPU acceleration
- Test unified memory access patterns via NVLink-C2C
- Always specify `--platform linux/arm64` for Docker containers
- Use NGC containers for NVIDIA-optimized images
- Document DGX OS specific configurations

**Success Criteria**:
- Ollama ARM64 official version installed
- GLM 4.7 model pulled successfully
- Inference completes with response time < 2 seconds
- GPU utilization is > 80% during inference
- ARM64 architecture confirmed
- Concurrent GLM instances utilize unified memory
- NVLink-C2G memory sharing confirmed at 273 GB/s
- Docker GPU pass-through works with `--gpus all`
- NGC container access verified
- Ollama ARM64 setup documented

**Dependencies**:
- Milestone 0.2 (Docker, Node.js installed)
- Milestone 0.3 (Monitoring tools installed)
- Internet connection for model download

### Milestone 0.5: Development Environment Validation

**Tasks**:
1. Verify CUDA 13 version: `nvcc --version`
2. Verify PyTorch version: `python3 -c "import torch; print(torch.__version__)"`
3. Verify TensorFlow version: `python3 -c "import tensorflow as tf; print(tf.__version__)"`
4. Test NGC container access and pull test image
5. Verify NVIDIA Container Toolkit functionality
6. Test Ollama GPU acceleration
7. Create verification script for all installations
8. Create documentation for Phase 0 setup

**Technical Approach**:
- Verify CUDA 13 is pre-installed on DGX OS
- Verify all AI framework versions (PyTorch, TensorFlow, JAX, TensorRT)
- Test NGC container: `docker pull nvcr.io/nvidia/pytorch:24.01-py3 --platform linux/arm64`
- Test NVIDIA Container Toolkit: `docker run --rm --gpus all nvidia/cuda:12.0-base-ubuntu22.04 nvidia-smi`
- Test Ollama with GPU: `ollama run glm-4.7 "test"` and verify GPU utilization
- Create `scripts/verify-phase0.sh` for automated verification
- Document all steps in `docs/phase0-setup.md`
- Record all version numbers and configurations

**Success Criteria**:
- CUDA 13 version verified
- All AI frameworks functional (PyTorch, TensorFlow, JAX, TensorRT)
- NGC container access working
- NVIDIA Container Toolkit verified
- Ollama GPU acceleration confirmed
- Phase 0 documentation complete
- Verification script passes all checks
- All version numbers documented

**Dependencies**:
- Milestone 0.1 (OS installed)
- Tailscale account available
- Cloudflare account (optional)

---

## Phase 1: Foundation Strengthening (Primary Goal)

**Duration**: Weeks 2-3
**Priority**: High (required for all subsequent work)

### Milestone 1.1: Local LLM Integration

**Tasks**:
1. Install Ollama ARM64 official version (NOT vLLM)
2. Pull GLM 4.7 model: `ollama pull glm-4.7`
3. Create Docker Compose configuration for Ollama service (platform: linux/arm64)
4. Configure GPU pass-through for NVLink-C2G unified memory (--gpus all)
5. Implement health check and API endpoints
6. Test inference quality with sample code generation tasks
7. Test concurrent GLM instances to utilize full 128GB unified memory
8. Verify Ollama OpenAI-compatible API

**Technical Approach**:
- Use Ollama ARM64 official version (stable, NOT vLLM due to partial ARM64 support)
- Pull GLM 4.7: `ollama pull glm-4.7`
- Configure Docker Compose with `platform: linux/arm64`
- Configure GPU access via NVIDIA Container Toolkit (pre-installed)
- Use `--gpus all` flag for GPU pass-through
- Expose OpenAI-compatible API for drop-in replacement
- Test concurrent instances to maximize 128GB unified memory utilization
- Document setup in `docs/ollama-setup.md`

**Success Criteria**:
- Ollama service starts successfully with GPU acceleration
- GLM 4.7 model pulled and ready
- Inference response time < 2 seconds for typical code generation
- API compatible with existing LLM abstraction layer
- Health check returns 200 OK
- Concurrent instances utilize unified memory efficiently

**Dependencies**:
- Milestone 0.4 (GLM deployment preparation)
- ASUS GX10 hardware available
- DGX OS with NVIDIA Container Toolkit (Milestone 0.2)
- Docker with GPU support configured (Milestone 0.2)

### Milestone 1.2: Test Infrastructure

**Tasks**:
1. Configure pytest for Python backend
2. Configure jest/vitest for TypeScript frontend
3. Implement coverage reporting with pytest-cov and c8
4. Add pre-commit hooks for test execution
5. Write initial characterization tests for core modules

**Technical Approach**:
- Use `pytest` with `pytest-asyncio` for async test support
- Use `vitest` for faster TypeScript test execution
- Configure coverage thresholds in pyproject.toml and vitest.config.ts
- Use `pre-commit` framework with `.pre-commit-config.yaml`
- Start with characterization tests for existing code

**Success Criteria**:
- Test suite executes in < 5 minutes
- Coverage reporting generates HTML and badge
- Pre-commit hooks run on git commit
- Initial coverage baseline established (current ~40%)

**Dependencies**:
- Python 3.13+ environment
- Node.js 20+ environment
- Existing codebase for characterization

### Milestone 1.3: CI/CD Pipeline

**Tasks**:
1. Create GitHub Actions workflow file `.github/workflows/quality-gate.yml`
2. Configure lint stage (ruff, eslint)
3. Configure type check stage (mypy, tsc)
4. Configure test stage (pytest, jest)
5. Configure security stage (bandit, semgrep)
6. Add PR comment integration for failure feedback

**Technical Approach**:
- Use composite actions for reusability
- Cache dependencies between jobs for speed
- Run jobs in parallel where possible
- Use `github-action-step-summary` for readable outputs
- Implement manual workflow dispatch for testing

**Success Criteria**:
- Workflow completes in < 10 minutes
- All quality gates pass on main branch
- PR failures provide specific remediation guidance
- Security scans integrated

**Dependencies**:
- Milestone 1.2 (test infrastructure)
- GitHub repository configured

---

## Phase 2: Operational Optimization (Secondary Goal)

**Duration**: Weeks 4-5
**Priority**: High (builds on Phase 1 foundation)

### Milestone 2.1: Hybrid LLM Mode Implementation

**Tasks**:
1. Extend Ralph Engine with task classification logic
2. Implement routing decision tree (planning vs. execution)
3. Add fallback mechanism with circuit breaker
4. Update `llm.yaml` to support `hybrid` mode
5. Implement routing metrics and logging

**Technical Approach**:
- Create `LLMRouter` class in Ralph Engine
- Use keyword-based classification for task type detection
- Implement exponential backoff for fallback (1s, 2s, 4s)
- Log all routing decisions to `logs/llm-routing.log`
- Add Prometheus metrics for routing distribution

**Success Criteria**:
- Planning tasks route to Claude (spec, architecture)
- Execution tasks route to GLM (code, tests)
- Fallback to Claude works when GLM fails
- Routing metrics visible in logs

**Dependencies**:
- Milestone 1.1 (GLM integration)
- Existing Ralph Engine codebase

### Milestone 2.2: GPU Acceleration Optimization

**Tasks**:
1. Benchmark GPU vs. CPU inference performance
2. Optimize GLM model loading (lazy loading, memory pinning)
3. Implement batch inference for multiple requests
4. Configure unified memory limits and monitoring (128GB)
5. Document performance characteristics for NVLink-C2G

**Technical Approach**:
- Use `nvml` library for GPU monitoring
- Implement request queue for batch processing
- Leverage 128GB unified memory for larger models
- Profile with `py-spy` or `scalene` for bottlenecks
- Document best practices in `docs/gpu-optimization.md`

**Success Criteria**:
- 8-10x faster inference vs. Claude API
- GPU utilization > 80% during inference
- Unified memory usage optimized for NVLink-C2G
- Response time P95 < 2 seconds

**Dependencies**:
- Milestone 1.1 (GLM integration)
- Milestone 2.1 (hybrid routing)

### Milestone 2.3: Performance Monitoring Dashboard

**Tasks**:
1. Deploy Prometheus for metrics collection
2. Deploy Grafana for visualization
3. Create custom exporters for LLM-specific metrics
4. Build dashboard panels for key metrics
5. Configure alerting thresholds

**Technical Approach**:
- Use Docker Compose for monitoring stack
- Create `LLMMetricsExporter` in Python
- Use Grafana provisioning for dashboard configuration
- Set up AlertManager for threshold alerts
- Document dashboard usage in `docs/monitoring.md`

**Success Criteria**:
- TRUST 5 score trend visible
- Test coverage percentage displayed
- LLM cost comparison calculated
- Response time distribution charted
- GPU utilization heatmap active

**Dependencies**:
- Milestone 1.1 (GLM integration)
- Milestone 2.1 (routing metrics)

---

## Phase 3: Scalability & Stabilization (Final Goal)

**Duration**: Weeks 6-9
**Priority**: Medium (optimizations and enhancements)

### Milestone 3.1: Automated Feedback Loop

**Tasks**:
1. Implement quality tracking per LLM (success rate, revisions)
2. Add A/B testing framework for routing strategies
3. Implement user feedback collection (approve/reject)
4. Adjust routing based on historical performance
5. Document feedback loop architecture

**Technical Approach**:
- Create `FeedbackCollector` for quality metrics
- Use SQLite for feedback storage
- Implement routing policy engine
- Add feedback CLI command for manual input
- Analyze feedback data weekly

**Success Criteria**:
- Quality metrics tracked per LLM
- Routing decisions improve over time
- User feedback incorporated into routing
- Feedback loop documented

**Dependencies**:
- Milestone 2.1 (hybrid routing)
- Milestone 2.3 (monitoring)

### Milestone 3.2: Distributed Agent Architecture

**Tasks**:
1. Research agent distribution patterns (if applicable)
2. Design agent communication protocol
3. Implement distributed task queue
4. Add agent health monitoring
5. Document distributed architecture

**Technical Approach**:
- Use Redis for task queue
- Implement agent registration/discovery
- Use Celery or Dramatiq for task distribution
- Add heartbeat monitoring for agents
- Create architecture diagrams

**Success Criteria**:
- Agents can run on separate machines
- Task distribution works reliably
- Agent failures are detected and handled
- Architecture is documented

**Dependencies**:
- Milestone 3.1 (feedback loop)
- Redis infrastructure

### Milestone 3.3: Disaster Recovery & Backup

**Tasks**:
1. Implement automated backup procedures
2. Create disaster recovery runbook
3. Test recovery procedures
4. Document rollback strategies
5. Implement monitoring for backup health

**Technical Approach**:
- Backup GLM model snapshots weekly
- Backup configuration files to git
- Backup metrics data to external storage
- Create recovery checklist
- Test recovery monthly

**Success Criteria**:
- Automated backups run successfully
- Recovery procedures tested and documented
- Rollback time < 1 hour
- Backup health monitored

**Dependencies**:
- All previous milestones
- External backup storage

---

## Technical Approach

### Architecture Design

**Three-Tier LLM Architecture**:

```
┌─────────────────────────────────────────────────────────────┐
│                    Alfred Orchestrator                       │
│                  (Task Classification)                        │
└────────────────────────┬────────────────────────────────────┘
                         │
             ┌───────────┴───────────┐
             │                       │
    ┌────────▼────────┐      ┌───────▼────────┐
    │  Planning Task  │      │ Execution Task │
    │  (Claude API)   │      │  (Local GLM)   │
    └─────────────────┘      └───────┬────────┘
                                     │
                         ┌───────────┴──────────┐
                         │   Ralph Router       │
                         │  ┌────────────────┐  │
                         │  │ Fallback Logic │  │
                         │  │  (Circuit      │  │
                         │  │   Breaker)     │  │
                         │  └────────────────┘  │
                         └──────────────────────┘
```

**Component Interaction**:

1. **Alfred Orchestrator**: Receives user task, classifies as planning or execution
2. **Ralph Router**: Routes to appropriate LLM based on task type
3. **Fallback Logic**: Detects failures, switches to Claude API if needed
4. **Monitoring**: Tracks all routing decisions and performance metrics

### Technology Stack

**Core Technologies**:
- **Python 3.13+**: Backend language
- **TypeScript 5.9+**: Frontend language
- **Docker Compose**: Container orchestration (platform: linux/arm64)
- **Ollama ARM64**: LLM runtime (NOT vLLM - partial ARM64 support)
- **CUDA 13**: Pre-installed on DGX OS
- **NGC Containers**: NVIDIA GPU Cloud optimized containers

**Testing Stack**:
- **pytest**: Python testing framework
- **vitest**: TypeScript testing framework
- **pytest-cov**: Coverage reporting
- **pre-commit**: Git hook framework

**Monitoring Stack**:
- **Prometheus**: Metrics collection
- **Grafana**: Visualization
- **AlertManager**: Alerting

**CI/CD Stack**:
- **GitHub Actions**: Workflow automation
- **ruff**: Python linting
- **eslint**: TypeScript linting
- **mypy**: Python type checking
- **tsc**: TypeScript type checking
- **bandit**: Python security linting
- **semgrep**: SAST security scanning

### Implementation Strategy

**Incremental Rollout**:
1. **Week 1-2**: Foundation infrastructure (GLM, tests, CI/CD)
2. **Week 3-4**: Hybrid routing and monitoring
3. **Week 5-8**: Optimization and enhancements

**Feature Flags**:
- Use environment variables to enable/disable hybrid mode
- Allow manual LLM selection via CLI flag
- Gradual rollout with percentage-based routing

**Testing Strategy**:
- Write tests before implementation (TDD)
- Use characterization tests for existing code
- Maintain 85%+ coverage throughout

**Quality Gates**:
- All code must pass CI/CD checks
- No deployment if coverage < 85%
- Security findings block merge

---

## Risk Management

### Technical Risks

**Risk**: GPU memory insufficient for GLM 4.7B
- **Mitigation**: Use quantization (4-bit/8-bit), implement CPU fallback

**Risk**: GLM quality insufficient for execution tasks
- **Mitigation**: A/B testing, manual override, fallback to Claude

**Risk**: CI/CD complexity causes delays
- **Mitigation**: Incremental rollout, feature flags

### Operational Risks

**Risk**: Team lacks GLM expertise
- **Mitigation**: Documentation, training, gradual knowledge transfer

**Risk**: Hardware failure impacts workflow
- **Mitigation**: Claude API fallback, disaster recovery

### Business Risks

**Risk**: Cost savings don't materialize
- **Mitigation**: Continuous monitoring, monthly cost reports

---

## Dependency Graph

```
Phase 0: Infrastructure Setup (Week 1)
├── Milestone 0.1 (OS Installation)
│   └── ASUS GX10 hardware
├── Milestone 0.2 (GPU Drivers & CUDA)
│   └── Milestone 0.1 (OS)
├── Milestone 0.3 (Dev Environment)
│   └── Milestone 0.2 (GPU drivers)
├── Milestone 0.4 (AI Tools)
│   └── Milestone 0.3 (Docker, Python, Node.js)
└── Milestone 0.5 (Monitoring & Utilities)
    └── Milestone 0.1 (OS), Milestone 0.2 (GPU)

Phase 1: Foundation (Weeks 2-3)
├── Milestone 1.1 (GLM Integration)
│   └── Milestone 0.3 (Docker GPU), Milestone 0.4 (Ollama)
├── Milestone 1.2 (Test Infrastructure)
│   └── Milestone 0.3 (Python 3.13, Node.js 20)
└── Milestone 1.3 (CI/CD Pipeline)
    └── Milestone 1.2 (tests), GitHub repo

Phase 2: Optimization (Weeks 4-5)
├── Milestone 2.1 (Hybrid Routing)
│   └── Milestone 1.1 (GLM), Ralph Engine
├── Milestone 2.2 (GPU Acceleration)
│   └── Milestone 1.1, Milestone 2.1
└── Milestone 2.3 (Monitoring)
    └── Milestone 1.1, Milestone 2.1

Phase 3: Scalability (Weeks 6-9)
├── Milestone 3.1 (Feedback Loop)
│   └── Milestone 2.1, Milestone 2.3
├── Milestone 3.2 (Distributed Agents)
│   └── Milestone 3.1, Redis
└── Milestone 3.3 (Disaster Recovery)
    └── All previous milestones
```

---

## Success Metrics

### Phase 0 Success (Week 1)
- [ ] DGX OS installed and bootable (Ubuntu 24.04 LTS)
- [ ] DGX Dashboard accessible
- [ ] 128GB unified memory recognized
- [ ] CUDA 13 verified with `nvcc --version`
- [ ] Memory bandwidth confirmed at 273 GB/s
- [ ] NVLink-C2C confirmed at 5x PCIe Gen 5 bandwidth
- [ ] Docker runs with GPU support (--gpus all flag)
- [ ] ARM64 platform specification verified (--platform linux/arm64)
- [ ] Python 3.13+, Node.js 20+ installed and functional
- [ ] Claude Code CLI connected and working
- [ ] Ollama ARM64 official installed (NOT vLLM)
- [ ] GLM 4.7 model pulled successfully
- [ ] NGC container access verified
- [ ] Monitoring tools installed (htop, nvtop)

### Phase 1 Success (Weeks 2-3)
- [ ] GLM service running with GPU acceleration
- [ ] Test infrastructure deployed with coverage reporting
- [ ] CI/CD pipeline passing quality gates

### Phase 2 Success (Weeks 4-5)
- [ ] Hybrid routing operational (Claude for planning, GLM for execution)
- [ ] 8-10x faster inference achieved
- [ ] Monitoring dashboard deployed

### Phase 3 Success (Weeks 6-9)
- [ ] Feedback loop improving routing decisions
- [ ] Distributed agents operational (optional)
- [ ] Disaster recovery tested and documented

### Overall Success
- [ ] TRUST 5 score: 0.90+/1.0
- [ ] Test coverage: 85%+
- [ ] LLM cost reduction: 70%+
- [ ] Response time: 8-10x faster

---

## Next Steps

1. **Review and approve this SPEC** with stakeholders
2. **Prepare DGX OS installation media**
3. **Execute `/moai:2-run SPEC-GX10-001`** to begin implementation
4. **Start with Phase 0** (DGX OS Setup)
5. **Track progress** using project management tools
6. **Adjust timeline** based on actual velocity

---

## Notes

- **DGX OS is the only supported OS** for ASUS GX10 (Ubuntu 24.04 LTS, ARM v9.2-A architecture)
- **DGX OS includes** pre-installed CUDA 13, PyTorch, TensorFlow, JAX, TensorRT, cuDNN, cuBLAS
- **Ollama ARM64 official is the recommended LLM runtime** (NOT vLLM - partial ARM64 support with known issues #16617, #30865)
- **128GB unified memory** allows larger models and concurrent GLM instances
- **NVLink-C2C** provides 273 GB/s bandwidth (5x PCIe Gen 5)
- **NVIDIA Container Toolkit is pre-installed** on DGX OS
- **Always specify `--platform linux/arm64`** for Docker containers
- **NGC containers provide ARM64-optimized images** for development
- **Docker GPU pass-through** requires `--gpus all` flag
- **Timeline estimates** are based on single developer working full-time
- **Phase 0 is now Week 1**, focusing on DGX OS setup
- **Parallel work** is possible where dependencies allow
- **Buffer time** should be added for unexpected issues
- **Continuous communication** with team recommended
- **Documentation** should be updated as implementation progresses
