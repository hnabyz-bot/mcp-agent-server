# Acceptance Criteria: SPEC-GX10-001

## Metadata

- **SPEC ID**: SPEC-GX10-001
- **Acceptance Version**: 1.3.0
- **Last Updated**: 2025-01-31
- **Format**: Given-When-Then (Gherkin)
- **Architecture**: ARM v9.2-A with 128GB unified memory, CUDA 13

---

## Overview

This document defines the acceptance criteria for the ASUS GX10 Optimization Plan. Each criterion is expressed in the Given-When-Then format to ensure clear, testable scenarios.

**TRUST 5 Score Target**: 0.90+/1.0
**Test Coverage Target**: 85%+
**LLM Cost Reduction Target**: 70%+
**Response Time Improvement Target**: 8-10x faster

---

## Phase 0 Acceptance: Infrastructure Setup

### AC-0.1: DGX OS Installation

**Scenario**: DGX OS is installed and bootable on ASUS GX10

**GIVEN** ASUS GX10 hardware is available
**AND** DGX OS installation media is prepared
**WHEN** DGX OS installation is completed
**THEN** system boots successfully
**AND** DGX Dashboard is accessible
**AND** user can log in
**AND** 128GB unified memory is recognized
**AND** system updates are installed
**AND** network connectivity is established
**AND** pre-installed AI stack is verified (CUDA, PyTorch, TensorFlow)

**Scenario**: DGX OS specific configuration is completed

**GIVEN** DGX OS is installed and bootable
**WHEN** DGX OS specific configuration is performed
**THEN** NVIDIA AI Software Stack versions are documented (CUDA 13, PyTorch, TensorFlow, JAX, TensorRT)
**AND** memory bandwidth is confirmed at 273 GB/s
**AND** NVLink-C2C specifications are confirmed (5x PCIe Gen 5)
**AND** firewall rules are configured
**AND** user accounts are set up
**AND** time zone and locale are configured
**AND** unified memory configuration is verified

### AC-0.2: Additional Development Tools

**Scenario**: Docker with GPU support is functional

**GIVEN** DGX OS is installed
**AND** Docker is installed
**AND** NVIDIA Container Toolkit is pre-installed
**WHEN** GPU Docker test is executed: `docker run --rm --gpus all --platform linux/arm64 nvidia/cuda:12.0-base-ubuntu22.04 nvidia-smi`
**THEN** command executes without errors
**AND** nvidia-smi output shows GPU information
**AND** GPU access from container is verified
**AND** ARM64 platform specification is confirmed

**Scenario**: Node.js and Claude Code CLI are installed

**GIVEN** DGX OS is installed
**WHEN** Node.js 20+ is installed via nvm
**THEN** `node --version` shows 20 or higher
**AND** `npm --version` is available
**AND** global packages can be installed

**GIVEN** Node.js is installed
**WHEN** Claude Code CLI is installed: `npm install -g @anthropic-ai/claude-code`
**THEN** `claude-code --version` executes successfully
**AND** API test command completes successfully
**AND** credentials are stored securely

**Scenario**: Git and SSH are configured for GitHub

**GIVEN** Git is installed
**AND** GitHub account is available
**WHEN** Git is configured with user identity
**AND** SSH keys are generated
**THEN** `git config --global user.name` and `user.email` are set
**AND** SSH key exists at `~/.ssh/id_ed25519`
**AND** SSH public key is added to GitHub account
**AND** `git@github.com` connection test succeeds

### AC-0.3: User Environment Setup

**Scenario**: Zsh with Oh My Zsh is configured

**GIVEN** DGX OS is installed
**WHEN** Zsh and Oh My Zsh are installed
**THEN** Zsh is set as default shell
**AND** Oh My Zsh is loaded
**AND** Syntax highlighting and autosuggestions are available
**AND** Shell customization is documented

**Scenario**: VPN and remote access are configured

**GIVEN** Tailscale account is available
**WHEN** Tailscale is installed and authenticated
**THEN** Tailscale connects without errors
**AND** VPN IP address is assigned
**AND** Remote machine access works
**AND** **IF Cloudflare Tunnel is configured**: `cloudflared` service is running

**Scenario**: System monitoring tools are functional

**GIVEN** DGX OS is installed
**WHEN** `htop` and `nvtop` are installed
**AND** monitoring tools are launched
**THEN** `htop` displays CPU, memory, and process information
**AND** `nvtop` displays GPU utilization, memory, and temperature
**AND** tools update in real-time

### AC-0.4: GLM Deployment Preparation

**Scenario**: Ollama ARM64 GLM inference is tested

**GIVEN** Docker and GPU are configured
**AND** Ollama ARM64 official is installed: `curl -fsSL https://ollama.com/install.sh | sh`
**WHEN** GLM 4.7 model is downloaded: `ollama pull glm-4.7`
**AND** test inference is run: `ollama run glm-4.7 "Write hello world in Python"`
**THEN** Ollama service starts without errors
**AND** GLM 4.7 model downloads successfully
**AND** inference completes with response time < 2 seconds
**AND** ARM64 architecture is confirmed
**AND** GPU utilization is > 80% during inference
**AND** unified memory (128GB) is accessible

**Scenario**: Docker GPU pass-through with Ollama is tested

**GIVEN** Docker with GPU support is configured
**AND** Ollama is installed
**WHEN** Ollama Docker container is run: `docker run --rm --gpus all --platform linux/arm64 ollama/ollama ollama run glm-4.7 "test"`
**THEN** container executes without errors
**AND** GPU is accessible from container
**AND** inference completes successfully
**AND** GPU utilization is > 0%

**Scenario**: Unified memory performance is benchmarked

**GIVEN** DGX OS with 128GB unified memory is installed
**AND** NVLink-C2C is active (273 GB/s bandwidth)
**WHEN** GLM inference benchmark is executed with concurrent instances
**THEN** unified memory access is verified
**AND** CPU-GPU memory sharing is confirmed
**AND** NVLink-C2C bandwidth is sustained
**AND** concurrent instances utilize unified memory
**AND** performance metrics are recorded
**AND** results are documented in `docs/phase0-setup.md`

### AC-0.5: Development Environment Validation

**Scenario**: Pre-installed AI stack is verified

**GIVEN** DGX OS is installed
**WHEN** pre-installed software is checked
**THEN** CUDA 13 version is documented via `nvcc --version`
**AND** PyTorch version is documented via `python3 -c "import torch; print(torch.__version__)"`
**AND** TensorFlow version is documented via `python3 -c "import tensorflow as tf; print(tf.__version__)"`
**AND** JAX version is documented via `python3 -c "import jax; print(jax.__version__)"`
**AND** all versions are recorded in `docs/phase0-setup.md`

**Scenario**: NGC container access is verified

**GIVEN** DGX OS is installed
**AND** Docker is configured
**WHEN** NGC container is pulled: `docker pull nvcr.io/nvidia/pytorch:24.01-py3 --platform linux/arm64`
**THEN** container downloads successfully
**AND** ARM64 platform specification is confirmed
**AND** NVIDIA-optimized image is verified
**AND** NGC access is documented

**Scenario**: Phase 0 documentation is complete

**GIVEN** All Phase 0 milestones are completed
**WHEN** documentation is compiled
**THEN** `docs/phase0-setup.md` documents all installation steps
**AND** DGX OS specific configurations are documented
**AND** Pre-installed software versions are documented
**AND** Unified memory configuration is documented
**AND** Troubleshooting section is included
**AND** Verification script `scripts/verify-phase0.sh` exists
**AND** All verification checks pass

---

## Phase 1 Acceptance: Foundation Strengthening

### AC-1.1: Ollama GLM Service Deployment

**Scenario**: Ollama GLM service starts successfully with GPU acceleration

**GIVEN** ASUS GX10 hardware with NVIDIA GPU is available
**AND** Docker with GPU support is configured (--gpus all)
**AND** Ollama ARM64 official is installed
**WHEN** the user executes `ollama serve` or Docker Compose for Ollama
**THEN** the Ollama service starts within 30 seconds
**AND** the health check endpoint `http://localhost:11434/health` returns 200 OK
**AND** GLM 4.7 model is loaded
**AND** GPU utilization is > 80% during inference
**AND** ARM64 architecture is confirmed
**AND** service logs show GPU acceleration enabled

**Scenario**: Ollama API is compatible with existing LLM abstraction

**GIVEN** the Ollama service is running
**AND** GLM 4.7 model is loaded
**AND** the existing LLM client code uses OpenAI-compatible API
**WHEN** a code generation request is sent to `http://localhost:11434/v1/chat/completions`
**THEN** the response contains generated code
**AND** response time is < 2 seconds
**AND** response format matches OpenAI API specification
**AND** GPU utilization is > 80% during inference

### AC-1.2: Test Infrastructure

**Scenario**: Test suite executes successfully with coverage reporting

**GIVEN** pytest is configured for Python backend
**AND** vitest is configured for TypeScript frontend
**AND** coverage plugins are installed (pytest-cov, c8)
**WHEN** the user executes `pytest --cov` and `npm test`
**THEN** all tests pass
**AND** coverage report is generated in HTML format
**AND** coverage badge is updated with current percentage
**AND** test execution completes in < 5 minutes

**Scenario**: Pre-commit hooks enforce test execution

**GIVEN** pre-commit framework is installed
**AND** `.pre-commit-config.yaml` is configured
**WHEN** the user executes `git commit`
**THEN** pre-commit hooks run automatically
**AND** tests are executed on changed files
**AND** commit is blocked if tests fail
**AND** user receives clear error message

### AC-1.3: CI/CD Pipeline

**Scenario**: Quality gates enforce code quality standards

**GIVEN** GitHub Actions workflow is configured
**AND** a pull request is created
**WHEN** the workflow is triggered
**THEN** lint stage executes (ruff, eslint)
**AND** type check stage executes (mypy, tsc)
**AND** test stage executes (pytest, jest)
**AND** security stage executes (bandit, semgrep)
**AND** build stage executes (Docker images)
**AND** deployment stage executes (main branch only)
**AND** any stage failure blocks subsequent stages

**Scenario**: Failed quality gates provide specific remediation guidance

**GIVEN** a pull request fails quality gates
**WHEN** the failure is detected
**THEN** a PR comment is posted with failure details
**AND** the comment includes specific file and line numbers
**AND** remediation guidance is provided
**AND** relevant documentation links are included

---

## Phase 2 Acceptance: Operational Optimization

### AC-2.1: Hybrid LLM Routing

**Scenario**: Planning tasks route to Claude API

**GIVEN** hybrid mode is enabled in `llm.yaml`
**AND** Ralph Engine routing logic is implemented
**WHEN** a planning task is submitted (spec creation, architecture design)
**THEN** the task is routed to Claude API
**AND** routing decision is logged
**AND** quality metrics are tracked for Claude usage

**Scenario**: Execution tasks route to local GLM

**GIVEN** hybrid mode is enabled in `llm.yaml`
**AND** Ralph Engine routing logic is implemented
**AND** GLM service is healthy
**WHEN** an execution task is submitted (code generation, test creation)
**THEN** the task is routed to local GLM
**AND** routing decision is logged
**AND** response time is < 2 seconds

**Scenario**: Fallback to Claude API when GLM fails

**GIVEN** hybrid mode is enabled
**AND** GLM service is unhealthy or times out
**WHEN** an execution task is submitted
**THEN** the task is automatically routed to Claude API
**AND** circuit breaker pattern is activated (3 consecutive failures)
**AND** fallback event is logged with timestamp
**AND** retry to GLM after cooldown period (60 seconds)

### AC-2.2: GPU Acceleration Performance

**Scenario**: GPU inference achieves 8-10x speed improvement

**GIVEN** Ollama GLM service is running with GPU acceleration
**AND** baseline Claude API response time is recorded (e.g., 15 seconds)
**WHEN** code generation tasks are executed on local GLM 4.7
**THEN** average response time is < 2 seconds (8-10x faster)
**AND** P95 response time is < 3 seconds
**AND** GPU utilization is > 80% during inference
**AND** ARM64 GPU acceleration is confirmed

**Scenario**: 128GB unified memory is utilized efficiently

**GIVEN** Ollama GLM service is configured with 128GB unified memory limit
**AND** NVLink-C2C provides 273 GB/s bandwidth
**WHEN** multiple concurrent inference tasks are executed
**THEN** unified memory usage is optimized across CPU and GPU
**AND** CPU-GPU memory sharing via NVLink-C2G works efficiently
**AND** system memory remains stable (no OOM errors)
**AND** concurrent instances utilize full 128GB capacity
**AND** NVLink-C2C bandwidth is sustained at ~273 GB/s

### AC-2.3: Performance Monitoring Dashboard

**Scenario**: Monitoring dashboard displays all required metrics

**GIVEN** Prometheus and Grafana are deployed
**AND** custom exporters are configured
**WHEN** the user accesses the Grafana dashboard
**THEN** TRUST 5 score trend is visible
**AND** test coverage percentage is displayed
**AND** LLM cost comparison is calculated
**AND** response time distribution is charted
**AND** GPU utilization heatmap is active

**Scenario**: Alerting triggers on threshold violations

**GIVEN** AlertManager is configured
**AND** alert thresholds are set (response time > 10s, GPU < 50%)
**WHEN** a threshold is violated
**THEN** an alert is fired via AlertManager
**AND** notification is sent to configured channels
**AND** alert includes metric details and timestamp

---

## Phase 3 Acceptance: Scalability & Stabilization

### AC-3.1: Automated Feedback Loop

**Scenario**: Quality metrics are tracked per LLM

**GIVEN** feedback collector is implemented
**AND** metrics storage is configured (SQLite)
**WHEN** LLM tasks are completed
**THEN** success rate is calculated per LLM
**AND** revision rate is tracked (user requested changes)
**AND** metrics are stored for historical analysis

**Scenario**: Routing decisions improve over time

**GIVEN** historical performance data is available
**AND** routing policy engine is implemented
**WHEN** new tasks are submitted
**THEN** routing decisions use historical performance
**AND** success rate improves over time
**AND** feedback loop is logged for analysis

### AC-3.2: Distributed Agent Architecture (Optional)

**Scenario**: Agents can run on separate machines

**GIVEN** Redis task queue is configured
**AND** agent registration is implemented
**WHEN** multiple agents are started on different machines
**THEN** agents register with the central registry
**AND** tasks are distributed across available agents
**AND** agent health is monitored via heartbeat

**Scenario**: Agent failures are detected and handled

**GIVEN** distributed agents are running
**AND** health monitoring is active
**WHEN** an agent fails (heartbeat timeout)
**THEN** tasks are reassigned to other agents
**AND** failure event is logged
**AND** alert is triggered for operator notification

### AC-3.3: Disaster Recovery & Backup

**Scenario**: Automated backups run successfully

**GIVEN** backup procedures are configured
**AND** backup schedule is set (weekly for models, daily for config)
**WHEN** scheduled backup time arrives
**THEN** GLM model snapshots are backed up
**AND** configuration files are backed up to git
**AND** metrics data is backed up to external storage
**AND** backup success is logged

**Scenario**: Recovery procedures restore system functionality

**GIVEN** a system failure has occurred
**AND** backups are available
**WHEN** recovery procedures are executed
**THEN** system is restored to previous state
**AND** recovery time is < 1 hour
**AND** all services are operational
**AND** data integrity is verified

---

## Quality Gates

### TRUST 5 Quality Gates

**Tested Pillar**:
- [ ] Test coverage is 85%+ for all modules
- [ ] All tests pass (unit, integration, E2E)
- [ ] Characterization tests exist for legacy code
- [ ] No deployment if coverage < 85%

**Readable Pillar**:
- [ ] Code passes ruff linting (Python)
- [ ] Code passes eslint linting (TypeScript)
- [ ] Naming conventions are followed
- [ ] Code is self-documenting with clear names

**Unified Pillar**:
- [ ] Code passes black formatting (Python)
- [ ] Code passes prettier formatting (TypeScript)
- [ ] Imports are sorted (isort, eslint-plugin-import)
- [ ] Style is consistent across codebase

**Secured Pillar**:
- [ ] Code passes bandit security linting (Python)
- [ ] Code passes semgrep SAST scanning
- [ ] No credentials in configuration files
- [ ] OWASP compliance verified

**Trackable Pillar**:
- [ ] Commit messages follow conventional format
- [ ] All commits reference SPEC or issue IDs
- [ ] LLM routing decisions are logged
- [ ] Performance metrics are tracked

### Performance Quality Gates

- [ ] Response time P95 < 2 seconds for Ollama GLM inference
- [ ] GPU utilization > 80% during inference
- [ ] Unified memory utilization tracked (up to 128GB)
- [ ] NVLink-C2C bandwidth sustained ~273 GB/s
- [ ] Service uptime > 99%
- [ ] LLM cost reduction > 70% vs. baseline

### Security Quality Gates

- [ ] No high-severity security vulnerabilities
- [ ] GLM service has no external network access
- [ ] All secrets are stored in environment variables
- [ ] Security scan passes before deployment

---

## Definition of Done

A feature is considered **DONE** when:

1. **Code Quality**:
   - [ ] All tests pass (unit, integration, E2E)
   - [ ] Test coverage is 85%+ for new code
   - [ ] Code passes all linters (ruff, eslint)
   - [ ] Code passes all type checkers (mypy, tsc)
   - [ ] Code passes security scans (bandit, semgrep)

2. **Documentation**:
   - [ ] README is updated with new features
   - [ ] API documentation is updated
   - [ ] Architecture diagrams reflect changes
   - [ ] Setup instructions are accurate

3. **Testing**:
   - [ ] Acceptance criteria are met
   - [ ] Given-When-Then scenarios pass
   - [ ] Edge cases are tested
   - [ ] Security tests pass

4. **Deployment**:
   - [ ] CI/CD pipeline passes all quality gates
   - [ ] Deployment to staging is successful
   - [ ] Smoke tests pass in staging
   - [ ] Monitoring confirms no regressions

5. **Monitoring**:
   - [ ] Metrics are collected and displayed
   - [ ] Alerts are configured for critical metrics
   - [ ] Dashboards are updated
   - [ ] Runbook exists for common issues

---

## Test Scenarios

### Phase 0 Testing

**Test Case TC-000**: DGX OS Installation
- **Preconditions**: ASUS GX10 hardware available, DGX OS installation media prepared
- **Action**: Install DGX OS
- **Expected Result**: System boots, DGX Dashboard accessible, 128GB unified memory recognized

**Test Case TC-001**: Pre-installed AI Stack Verification
- **Preconditions**: DGX OS installed
- **Action**: Check CUDA, PyTorch, TensorFlow versions
- **Expected Result**: All versions documented, software functional

**Test Case TC-002**: Docker GPU Support
- **Preconditions**: DGX OS installed, Docker installed
- **Action**: Run `docker run --rm --gpus all nvidia/cuda:12.0-base-ubuntu22.04 nvidia-smi`
- **Expected Result**: Container shows GPU information

**Test Case TC-003**: Development Environment
- **Preconditions**: DGX OS installed
- **Action**: Install Python 3.13+, Node.js 20+, Git
- **Expected Result**: All tools available in PATH, versions correct

**Test Case TC-004**: Claude Code CLI Setup
- **Preconditions**: Node.js installed, API key available
- **Action**: Install Claude Code CLI, configure credentials
- **Expected Result**: CLI runs, API test succeeds

**Test Case TC-005**: Ollama ARM64 GLM Inference
- **Preconditions**: Docker GPU configured, Ollama installed
- **Action**: Pull GLM 4.7 model, run inference test
- **Expected Result**: Model downloads, inference completes < 2s, GPU utilized > 80%, unified memory accessible, ARM64 confirmed

**Test Case TC-005a**: Ollama Docker GPU Pass-through
- **Preconditions**: Docker with GPU support
- **Action**: Run `docker run --rm --gpus all --platform linux/arm64 ollama/ollama ollama run glm-4.7 "test"`
- **Expected Result**: Container runs, GPU accessible, inference succeeds

**Test Case TC-005b**: NGC Container Access
- **Preconditions**: DGX OS installed, Docker configured
- **Action**: Pull NGC container `nvcr.io/nvidia/pytorch:24.01-py3 --platform linux/arm64`
- **Expected Result**: Container downloads, ARM64 platform verified

### Functional Testing

**Test Case TC-006**: Ollama GLM Service Startup
- **Preconditions**: Docker installed, GPU drivers installed, Ollama installed
- **Action**: Run `ollama serve` or Docker Compose for Ollama
- **Expected Result**: Service starts in < 30s, health check returns 200, GLM 4.7 loaded

**Test Case TC-007**: Hybrid Routing - Planning Task
- **Preconditions**: Hybrid mode enabled, Claude API configured
- **Action**: Submit spec creation task
- **Expected Result**: Task routed to Claude, logged in routing.log

**Test Case TC-008**: Hybrid Routing - Execution Task
- **Preconditions**: Hybrid mode enabled, Ollama GLM service healthy
- **Action**: Submit code generation task
- **Expected Result**: Task routed to GLM 4.7, response time < 2s, GPU utilization > 80%

**Test Case TC-009**: Fallback Mechanism
- **Preconditions**: Hybrid mode enabled, GLM service stopped
- **Action**: Submit execution task
- **Expected Result**: Task routed to Claude, fallback logged

### Performance Testing

**Test Case TC-010**: Response Time Benchmark
- **Preconditions**: Ollama GLM service running with GPU
- **Action**: Execute 100 code generation tasks on GLM 4.7
- **Expected Result**: P95 response time < 2s, GPU utilization > 80%

**Test Case TC-011**: GPU Utilization and Unified Memory
- **Preconditions**: Ollama GLM service running
- **Action**: Monitor GPU during 50 inference tasks
- **Expected Result**: GPU utilization > 80%, unified memory usage tracked, NVLink-C2C bandwidth ~273 GB/s

### Security Testing

**Test Case TC-012**: OWASP Compliance
- **Preconditions**: Codebase ready
- **Action**: Run semgrep with OWASP ruleset
- **Expected Result**: Zero high-severity findings

**Test Case TC-013**: Credential Management
- **Preconditions**: Configuration files exist
- **Action**: Scan for hardcoded secrets
- **Expected Result**: No credentials in config files

### Integration Testing

**Test Case TC-014**: End-to-End Workflow
- **Preconditions**: Full system deployed
- **Action**: Submit complete workflow (spec → code → test)
- **Expected Result**: All stages complete, routing correct, metrics logged

**Test Case TC-015**: CI/CD Pipeline
- **Preconditions**: Pull request created
- **Action**: Trigger GitHub Actions workflow
- **Expected Result**: All stages pass, deployment successful

---

## Verification Methods

### Phase 0 Verification (Infrastructure Setup)

**Automated Verification Script**:
- Run `scripts/verify-phase0.sh` to check all installations
- Verify OS boot and login
- Check NVIDIA drivers with `nvidia-smi`
- Check CUDA with `nvcc --version`
- Verify Docker GPU with `docker run --gpus all nvidia/cuda:12.0-base nvidia-smi`
- Verify Python version with `python3 --version`
- Verify Node.js version with `node --version`
- Test Claude Code CLI connectivity
- Test Ollama GLM inference

**Manual Verification**:
- Visual inspection of GUI (if Windows 11 Pro)
- Manual testing of SSH and GitHub connectivity
- Manual verification of Tailscale VPN connection
- Review of monitoring tools (htop, nvtop)
- Review of documentation completeness

**Documentation Review**:
- Verify `docs/phase0-setup.md` completeness
- Check OS-specific configuration sections
- Verify troubleshooting guide exists
- Confirm verification script is executable

### Automated Verification

**Continuous Integration**:
- GitHub Actions workflows run on every PR
- Quality gates enforce standards automatically
- Test coverage reports generated automatically

**Automated Testing**:
- pytest for Python backend
- vitest for TypeScript frontend
- Coverage tracking with pytest-cov and c8

**Security Scanning**:
- bandit for Python security linting
- semgrep for SAST scanning
- OWASP compliance verification

### Manual Verification

**User Acceptance Testing**:
- Manual testing of hybrid routing scenarios
- Verification of fallback mechanisms
- Testing of manual override capabilities

**Performance Validation**:
- Manual benchmarking of response times
- GPU utilization monitoring
- Cost calculation verification

**Documentation Review**:
- Review of setup instructions
- Verification of API documentation
- Validation of runbook procedures

### Metrics Verification

**TRUST 5 Score**:
- Automated calculation from quality metrics
- Target: 0.90+/1.0

**Test Coverage**:
- Automated coverage reporting
- Target: 85%+ across all modules

**Cost Reduction**:
- Monthly cost comparison reports
- Target: 70%+ reduction vs. baseline

**Response Time**:
- P95 response time monitoring
- Target: < 2 seconds for GLM inference

---

## Sign-off Criteria

**Phase 0 Sign-off**:
- [ ] DGX OS (Ubuntu 24.04 LTS) installed and bootable
- [ ] DGX Dashboard accessible
- [ ] 128GB unified memory recognized
- [ ] CUDA 13 verified with nvcc
- [ ] Memory bandwidth confirmed at 273 GB/s
- [ ] NVLink-C2C confirmed at 5x PCIe Gen 5
- [ ] Docker runs with GPU support (--gpus all)
- [ ] ARM64 platform specification verified
- [ ] Python 3.13+, Node.js 20+ installed
- [ ] Claude Code CLI connected
- [ ] Ollama ARM64 official installed (NOT vLLM)
- [ ] GLM 4.7 model pulled
- [ ] NGC container access verified
- [ ] Monitoring tools installed
- [ ] Phase 0 documentation complete

**Phase 1 Sign-off**:
- [ ] Ollama GLM service operational (GLM 4.7)
- [ ] Test infrastructure deployed
- [ ] CI/CD pipeline passing
- [ ] Stakeholder approval obtained

**Phase 2 Sign-off**:
- [ ] Hybrid routing operational
- [ ] Performance targets met
- [ ] Monitoring dashboard deployed
- [ ] Stakeholder approval obtained

**Phase 3 Sign-off**:
- [ ] Feedback loop operational
- [ ] Distributed agents tested (optional)
- [ ] Disaster recovery validated
- [ ] Final stakeholder approval obtained

**Final Sign-off**:
- [ ] All acceptance criteria met
- [ ] TRUST 5 score: 0.90+/1.0
- [ ] Test coverage: 85%+
- [ ] LLM cost reduction: 70%+
- [ ] Response time: 8-10x faster
- [ ] Documentation complete
- [ ] Project delivered

---

## Notes

- Acceptance criteria should be verified incrementally as each milestone is completed
- Automated verification is preferred where possible
- Manual testing should focus on user experience and edge cases
- All verification results should be documented
- Stakeholders should be involved in sign-off decisions
- Acceptance criteria may be adjusted based on project feedback
