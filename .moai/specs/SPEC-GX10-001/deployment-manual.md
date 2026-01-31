# ASUS GX10 System Build Manual

## Metadata

- **Manual ID**: DEPLOY-GX10-001
- **SPEC ID**: SPEC-GX10-001
- **Version**: 1.0.0
- **Created**: 2025-01-31
- **Target Hardware**: ASUS Ascent GX10 (NVIDIA GB10 Grace Blackwell Superchip)
- **Target OS**: DGX OS (Ubuntu 24.04 LTS + NVIDIA AI Stack)

---

## Table of Contents

1. [Pre-Installation Checklist](#pre-installation-checklist)
2. [Phase 0: DGX OS Installation](#phase-0-dgx-os-installation)
3. [Phase 1: Initial Configuration](#phase-1-initial-configuration)
4. [Phase 2: AI Environment Setup](#phase-2-ai-environment-setup)
5. [Phase 3: Development Tools](#phase-3-development-tools)
6. [Phase 4: GLM Deployment](#phase-4-glm-deployment)
7. [Phase 5: Performance Benchmarking](#phase-5-performance-benchmarking)
8. [Phase 6: Monitoring Setup](#phase-6-monitoring-setup)
9. [Troubleshooting](#troubleshooting)
10. [Maintenance Guide](#maintenance-guide)

---

## Pre-Installation Checklist

### Hardware Requirements

- [ ] ASUS Ascent GX10 device
- [ ] Display monitor (HDMI/DisplayPort)
- [ ] Keyboard and mouse
- [ ] Network connection (Ethernet recommended for initial setup)
- [ ] Power cable (provided with GX10)

### Network Requirements

- [ ] Internet connection for DGX OS installation
- [ ] Stable WiFi (for Wi-Fi 7) or 10 GbE LAN
- [ ] GitHub account (for SSH key setup)
- [ ] Claude API credentials (for Claude Code CLI)

### Software Requirements

- [ ] DGX OS installation media (USB or network boot)
- [ ] NVIDIA NGC account (free registration)
- [ ] GitHub personal access token or SSH key pair

### Time Estimate

- **Total Time**: 4-6 hours
- **DGX OS Installation**: 1-2 hours
- **Configuration & Setup**: 2-3 hours
- **Benchmarking**: 1 hour

---

## Phase 0: DGX OS Installation

### Step 0.1: Prepare Installation Media

#### Option A: USB Installation (Recommended)

```bash
# On a separate machine
# Download DGX OS ISO from NVIDIA portal
wget https://developer.nvidia.com/dgx-os-downloads/dgx-os-7.0.0.iso

# Create bootable USB (Linux/Mac)
sudo dd if=dgx-os-7.0.0.iso of=/dev/sdX bs=4M status=progress sync

# Create bootable USB (Windows)
# Use Rufus: https://rufus.ie/
# Select ISO and target USB drive
```

#### Option B: Network Boot (PXE)

Requires network boot server setup. Refer to NVIDIA DGX OS documentation for PXE boot configuration.

### Step 0.2: Boot from Installation Media

1. **Connect GX10 to monitor and keyboard**
2. **Power on the device**
3. **Enter boot menu** (typically F12 or Del key)
4. **Select USB or network boot option**
5. **Follow DGX OS installer prompts**

### Step 0.3: Install DGX OS

**Installer Selection**:
- Choose "DGX OS (Ubuntu 24.04 LTS)" when prompted
- Select "Erase disk and install DGX OS" for fresh installation
- Set timezone, keyboard layout, and user credentials

**Partition Layout** (Automatic):
- DGX OS uses optimized partitioning for ARM64
- No manual partitioning required
- 128GB unified memory automatically configured

### Step 0.4: Complete Installation

1. **Wait for installation to complete** (~30-45 minutes)
2. **Remove installation media** when prompted
3. **Reboot the system**
4. **Login with created user account**

### Step 0.5: Verify Installation

```bash
# Check OS version
lsb_release -a
# Expected: Ubuntu 24.04 LTS with DGX OS branding

# Check kernel
uname -a
# Expected: ARM64 kernel with NVIDIA optimizations

# Check CUDA version
nvcc --version
# Expected: CUDA 13.0 or later

# Check GPU recognition
nvidia-smi
# Expected: GB10 superchip information, 128GB memory

# Check memory
free -h
# Expected: ~128GB total memory
```

---

## Phase 1: Initial Configuration

### Step 1.1: Update System

```bash
# Update package lists
sudo apt update

# Upgrade installed packages
sudo apt upgrade -y

# Install essential tools
sudo apt install -y \
    build-essential \
    git \
    curl \
    wget \
    vim \
    htop \
    neofetch \
    net-tools
```

### Step 1.2: Configure Network

#### Wi-Fi 7 Setup (if applicable)

```bash
# Check Wi-Fi status
nmcli dev wifi

# Connect to Wi-Fi network
nmcli dev wifi connect "SSID-NAME" password "PASSWORD"

# Verify connection
ping -c 4 8.8.8.8
```

#### 10 GbE LAN Setup (if applicable)

```bash
# Check network interfaces
ip link show

# Configure static IP (optional)
sudo nano /etc/netplan/01-netcfg.yaml

# Example configuration:
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: no
      addresses:
        - 192.168.1.100/24
      routes:
        - to: default
          via: 192.168.1.1
      nameservers:
        addresses: [8.8.8.8, 8.8.4.4]

# Apply configuration
sudo netplan apply
```

### Step 1.3: Configure User Environment

#### Install Zsh and Oh My Zsh

```bash
# Install Zsh
sudo apt install -y zsh

# Set Zsh as default shell
chsh -s $(which zsh)

# Install Oh My Zsh
sh -c "$(curl -fsSL https://raw.github.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"

# Configure .zshrc
nano ~/.zshrc

# Add useful aliases:
alias ll='ls -alF'
alias la='ls -A'
alias l='ls -CF'
alias docker-gpu='docker run --rm --gpus all'
alias nvtop='watch -n 1 nvidia-smi'
```

#### Configure Git

```bash
# Set Git identity
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Generate SSH key for GitHub
ssh-keygen -t ed25519 -C "your.email@example.com"

# Display SSH public key
cat ~/.ssh/id_ed25519.pub
# Copy this key to GitHub Settings > SSH and GPG keys
```

### Step 1.4: Verify DGX Stack

```bash
# Check NVIDIA driver version
cat /proc/driver/nvidia/version

# Check CUDA libraries
ldconfig -p | grep cuda

# Verify PyTorch installation
python3 -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.version.cuda}')"

# Verify TensorFlow installation
python3 -c "import tensorflow as tf; print(f'TensorFlow: {tf.__version__}')"

# Check NVIDIA Container Toolkit
docker --version
nvidia-container-cli --version
```

---

## Phase 2: AI Environment Setup

### Step 2.1: Install Python Development Environment

```bash
# Install pyenv for Python version management
curl https://pyenv.run | bash

# Add pyenv to PATH
echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.zshrc
echo 'command -v pyenv >/dev/null || export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.zshrc
echo 'eval "$(pyenv init -)"' >> ~/.zshrc

# Reload shell
source ~/.zshrc

# Install Python 3.13
pyenv install 3.13.0
pyenv global 3.13.0

# Verify Python version
python --version
# Expected: Python 3.13.0

# Install essential Python packages
pip install --upgrade pip
pip install \
    pytest \
    pytest-asyncio \
    pytest-cov \
    ruff \
    mypy \
    black \
    isort \
    virtualenv
```

### Step 2.2: Install Node.js Development Environment

```bash
# Install nvm (Node Version Manager)
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash

# Load nvm
export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"

# Install Node.js 20 LTS
nvm install 20
nvm use 20
nvm alias default 20

# Verify Node.js version
node --version
# Expected: v20.x.x

npm --version
# Expected: 10.x.x

# Install global npm packages
npm install -g \
    typescript \
    vitest \
    eslint \
    prettier \
    @typescript-eslint/eslint-plugin
```

### Step 2.3: Configure Python Virtual Environment

```bash
# Create project directory
mkdir -p ~/projects/mcp-agent-server
cd ~/projects/mcp-agent-server

# Create virtual environment
python -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Upgrade pip
pip install --upgrade pip
```

### Step 2.4: Clone mcp-agent-server Repository

```bash
# Clone repository (adjust URL as needed)
git clone git@github.com:your-org/mcp-agent-server.git

# Or use HTTPS if SSH not configured
# git clone https://github.com/your-org/mcp-agent-server.git

cd mcp-agent-server

# Install project dependencies
pip install -e .
```

---

## Phase 3: Development Tools

### Step 3.1: Install Claude Code CLI

```bash
# Install Claude Code CLI
npm install -g @anthropic-ai/claude-code

# Authenticate with Claude API
claude auth login

# Verify installation
claude --version
```

### Step 3.2: Configure Docker GPU Support

```bash
# Verify NVIDIA Container Toolkit
docker run --rm --gpus all nvidia/cuda:13.0-base-ubuntu24.04 nvidia-smi

# Expected output: GPU information with 128GB memory

# Test ARM64 container
docker run --rm --platform linux/arm64 ubuntu:24.04 uname -m
# Expected: aarch64
```

### Step 3.3: Install Additional Utilities

```bash
# Install monitoring tools
sudo apt install -y \
    nvtop \
    sysstat \
    iotop

# Install network tools
sudo apt install -y \
    tailscale \
    cloudflared

# Initialize Tailscale (optional)
sudo tailscale up

# Verify Tailscale connection
tailscale status
```

---

## Phase 4: GLM Deployment

### Step 4.1: Install Ollama ARM64

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

# Verify installation
ollama --version
# Expected: Ollama is running

# Check Ollama service
systemctl status ollama
```

### Step 4.2: Pull GLM 4.7 Model

```bash
# Pull GLM 4.7 model
ollama pull glm-4.7

# Verify model download
ollama list
# Expected: glm-4.7 in the list
```

### Step 4.3: Test GLM Inference

```bash
# Test basic inference
ollama run glm-4.7 "Write hello world in Python"

# Expected response: Python code

# Test with specific prompt
ollama run glm-4.7 "Explain NVLink-C2G technology in simple terms"

# Verify GPU utilization during inference
# Open another terminal and run:
nvidia-smi lmonquery
# Expected: GPU utilization > 80%
```

### Step 4.4: Test Docker GPU Pass-Through with Ollama

```bash
# Run Ollama in Docker with GPU support
docker run --rm \
    --gpus all \
    --platform linux/arm64 \
    -v ollama:/root/.ollama \
    -p 11434:11434 \
    ollama/ollama \
    ollama run glm-4.7 "Test from Docker"

# Verify response
# Expected: Successful response from GLM 4.7
```

### Step 4.5: Create Docker Compose Configuration

```bash
# Create docker-compose.yml for GLM service
cat > ~/projects/mcp-agent-server/docker-compose.glm.yml <<EOF
services:
  glm:
    image: ollama/ollama:latest
    platform: linux/arm64
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              count: all
              capabilities: [gpu]
    ports:
      - "11434:11434"
    volumes:
      - glm-data:/root/.ollama
    environment:
      - OLLAMA_HOST=0.0.0.0
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:11434/health"]
      interval: 30s
      timeout: 10s
      retries: 3

volumes:
  glm-data:
EOF

# Start GLM service
docker-compose -f docker-compose.glm.yml up -d

# Verify service is running
docker-compose -f docker-compose.glm.yml ps

# Test health check
curl http://localhost:11434/health
# Expected: {"status":"ok"}
```

### Step 4.6: Test OpenAI-Compatible API

```bash
# Test OpenAI-compatible API endpoint
curl http://localhost:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "glm-4.7",
    "messages": [{"role": "user", "content": "Say hello"}]
  }'

# Expected: JSON response with GLM completion
```

---

## Phase 5: Performance Benchmarking

### Step 5.1: GPU Memory Benchmark

```bash
# Create memory benchmark script
cat > ~/benchmark-memory.sh <<'EOF'
#!/bin/bash
echo "=== GPU Memory Benchmark ==="

# Check total memory
nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits

# Run inference with monitoring
echo "Running 10 consecutive inferences..."
for i in {1..10}; do
  echo "Inference $i:"
  nvidia-smi --query-gpu=memory.used,memory.free,utilization.gpu --format=csv,noheader
  ollama run glm-4.7 "Write a Python function to calculate fibonacci numbers" > /dev/null
  sleep 1
done

echo "=== Benchmark Complete ==="
EOF

chmod +x ~/benchmark-memory.sh
~/benchmark-memory.sh
```

### Step 5.2: Response Time Benchmark

```bash
# Create response time benchmark
cat > ~/benchmark-response.sh <<'EOF'
#!/bin/bash
echo "=== Response Time Benchmark ==="

for i in {1..20}; do
  START=$(date +%s%N)
  ollama run glm-4.7 "What is the capital of France?" > /dev/null
  END=$(date +%s%N)
  DURATION=$(( (END - START) / 1000000 ))
  echo "Inference $i: ${DURATION}ms"
done

echo "=== Average Calculation ==="
EOF

chmod +x ~/benchmark-response.sh
~/benchmark-response.sh
```

### Step 5.3: Concurrent Instance Test

```bash
# Test multiple concurrent GLM instances
cat > ~/benchmark-concurrent.sh <<'EOF'
#!/bin/bash
echo "=== Concurrent Instance Test ==="

# Run 5 concurrent instances
for i in {1..5}; do
  (
    echo "Instance $i started"
    time ollama run glm-4.7 "Write a detailed explanation of machine learning" > /tmp/glm_$i.txt
    echo "Instance $i completed"
  ) &
done

# Wait for all instances to complete
wait

echo "=== All instances completed ==="

# Check results
ls -lh /tmp/glm_*.txt
EOF

chmod +x ~/benchmark-concurrent.sh
~/benchmark-concurrent.sh
```

### Step 5.4: NVLink-C2G Bandwidth Test

```bash
# Create NVLink bandwidth test
cat > ~/benchmark-nvlink.sh <<'EOF'
#!/bin/bash
echo "=== NVLink-C2G Bandwidth Test ==="

# Check NVLink status
nvidia-smi topo -m

# Run memory transfer test
python3 <<'PYTHON'
import torch
import time

# Check CUDA availability
print(f"CUDA Available: {torch.cuda.is_available()}")
print(f"CUDA Device: {torch.cuda.get_device_name(0)}")
print(f"Total Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")

# Allocate tensor on CPU
cpu_tensor = torch.randn(10000, 10000)

# Transfer to GPU multiple times and measure time
iterations = 100
start = time.time()
for _ in range(iterations):
    gpu_tensor = cpu_tensor.to('cuda')
end = time.time()

avg_time = (end - start) / iterations
bandwidth = (cpu_tensor.element_size() * cpu_tensor.numel()) / (avg_time * 1e9)

print(f"Average Transfer Time: {avg_time*1000:.2f} ms")
print(f"Effective Bandwidth: {bandwidth:.2f} GB/s")
PYTHON

echo "=== NVLink Test Complete ==="
EOF

chmod +x ~/benchmark-nvlink.sh
~/benchmark-nvlink.sh
```

### Step 5.5: Benchmark Summary

```bash
# Create comprehensive benchmark report
cat > ~/benchmark-report.md <<EOF
# ASUS GX10 Performance Benchmark Report

**Date**: $(date)
**System**: ASUS Ascent GX10 (GB10 Superchip)
**OS**: DGX OS (Ubuntu 24.04 LTS)

## Hardware Specifications

- **CPU**: NVIDIA Grace ARM v9.2-A (20 cores)
- **GPU**: NVIDIA Blackwell (integrated)
- **Memory**: 128GB LPDDR5x unified
- **Interconnect**: NVLink-C2C

## Software Stack

- **CUDA**: $(nvcc --version | grep release | awk '{print $5}')
- **Driver**: $(nvidia-smi --query-gpu=driver_version --format=csv,noheader)
- **Ollama**: $(ollama --version)
- **GLM Model**: glm-4.7

## Performance Metrics

### GPU Memory
- Total Memory: $(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1) MB
- Available Memory: $(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1) MB

### Response Time
(To be filled after running benchmark-response.sh)

### Concurrent Instances
(To be filled after running benchmark-concurrent.sh)

### NVLink Bandwidth
(To be filled after running benchmark-nvlink.sh)

## Notes

- All benchmarks run with Ollama GLM 4.7
- Docker platform: linux/arm64
- GPU acceleration enabled
- System idle during benchmarks
EOF

cat ~/benchmark-report.md
```

---

## Phase 6: Monitoring Setup

### Step 6.1: Install Monitoring Tools

```bash
# Install nvtop for GPU monitoring
sudo apt install -y nvtop

# Run nvtop to verify
nvtop
# Press 'q' to quit
```

### Step 6.2: Configure System Monitoring

```bash
# Create custom monitoring script
cat > ~/monitor-system.sh <<'EOF'
#!/bin/bash

clear
while true; do
  echo "=== ASUS GX10 System Monitor ==="
  echo "Time: $(date)"
  echo ""

  echo "--- GPU Status ---"
  nvidia-smi --query-gpu=name,temperature.gpu,utilization.gpu,memory.used,memory.total --format=csv,noheader

  echo ""
  echo "--- Memory Usage ---"
  free -h

  echo ""
  echo "--- CPU Usage ---"
  top -bn1 | head -5

  echo ""
  echo "--- Ollama Service ---"
  systemctl status ollama | grep Active

  echo ""
  echo "--- Docker Containers ---"
  docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

  echo ""
  sleep 5
done
EOF

chmod +x ~/monitor-system.sh
```

### Step 6.3: Setup Logging

```bash
# Create logs directory
mkdir -p ~/logs/glm

# Create GLM request logger
cat > ~/log-glm.sh <<'EOF'
#!/bin/bash

LOG_FILE=~/logs/glm/glm-requests-$(date +%Y%m%d).log
mkdir -p ~/logs/glm

echo "Logging GLM requests to $LOG_FILE"

while IFS= read -r line; do
  echo "[$(date +%Y-%m-%d:%H:%M:%S)] $line" >> "$LOG_FILE"
done
EOF

chmod +x ~/log-glm.sh
```

---

## Troubleshooting

### Common Issues and Solutions

#### Issue 1: Ollama Fails to Start

```bash
# Check Ollama service status
systemctl status ollama

# Restart Ollama
sudo systemctl restart ollama

# Check logs
journalctl -u ollama -n 50 --no-pager

# Solution: Reinstall Ollama
curl -fsSL https://ollama.com/install.sh | sh
```

#### Issue 2: Docker GPU Pass-Through Not Working

```bash
# Verify NVIDIA Container Toolkit
nvidia-container-cli --version

# Reinstall NVIDIA Container Toolkit
sudo apt install -y nvidia-container-toolkit

# Restart Docker
sudo systemctl restart docker

# Test GPU access
docker run --rm --gpus all nvidia/cuda:13.0-base-ubuntu24.04 nvidia-smi
```

#### Issue 3: Out of Memory Errors

```bash
# Check current memory usage
nvidia-smi

# Reduce Ollama memory limit (if needed)
# Edit Ollama service configuration
sudo systemctl edit ollama

# Add:
[Service]
Environment="OLLAMA_MAX_LOADED_MODES=1"

# Reload and restart
sudo systemctl daemon-reload
sudo systemctl restart ollama
```

#### Issue 4: ARM64 Container "exec format error"

```bash
# Always specify platform for Docker
docker run --rm --platform linux/arm64 ubuntu:24.04 uname -m

# For docker-compose, add to service:
platform: linux/arm64

# Verify architecture
uname -m
# Expected: aarch64
```

#### Issue 5: Slow Inference Performance

```bash
# Check GPU utilization
nvidia-smi dmon -s u

# Verify GPU acceleration is enabled
ollama run glm-4.7 "test" &
nvidia-smi

# If utilization is low, check:
# 1. Ollama is using GPU (not CPU)
# 2. No thermal throttling
nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader

# 3. Power limits
nvidia-smi -pm 1  # Enable persistence mode
nvidia-smi -pl 250  # Set power limit (adjust as needed)
```

### Getting Help

- **DGX OS Documentation**: https://docs.nvidia.com/dgx/
- **DGX Spark Guide**: https://docs.nvidia.com/dgx/dgx-spark/
- **Ollama GitHub**: https://github.com/ollama/ollama
- **NVIDIA Developer Forums**: https://forums.developer.nvidia.com/

---

## Maintenance Guide

### Regular Maintenance Tasks

#### Daily

```bash
# Check system status
~/monitor-system.sh

# Review logs
tail -f ~/logs/glm/glm-requests-$(date +%Y%m%d).log
```

#### Weekly

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Clean Docker cache
docker system prune -a

# Check disk space
df -h

# Backup configuration files
tar -czf ~/backups/config-$(date +%Y%m%d).tar.gz \
  ~/.zshrc \
  ~/.gitconfig \
  ~/projects/mcp-agent-server/docker-compose.glm.yml
```

#### Monthly

```bash
# Update Ollama models
ollama pull glm-4.7

# Run full benchmarks
~/benchmark-memory.sh
~/benchmark-response.sh
~/benchmark-concurrent.sh

# Review performance trends
cat ~/benchmark-report.md
```

### Backup Strategy

#### Configuration Backup

```bash
# Create backup script
cat > ~/backup-config.sh <<'EOF'
#!/bin/bash

BACKUP_DIR=~/backups/$(date +%Y%m%d)
mkdir -p "$BACKUP_DIR"

# Backup configurations
cp -r ~/.zshrc "$BACKUP_DIR/"
cp -r ~/.gitconfig "$BACKUP_DIR/"
cp -r ~/projects/mcp-agent-server "$BACKUP_DIR/"

# Backup Ollama models (optional, large)
# cp -r ~/.ollama "$BACKUP_DIR/"

echo "Backup complete: $BACKUP_DIR"
EOF

chmod +x ~/backup-config.sh
```

#### System State Backup

```bash
# Create system snapshot
sudo apt install -y timeshift

# Launch Timeshift (GUI)
sudo timeshift-gtk

# Or use CLI
sudo timeshift --create --comments "Monthly backup"
```

---

## Next Steps

After completing this manual:

1. **Run all benchmarks** and record results in `~/benchmark-report.md`
2. **Verify all services** are running correctly
3. **Test development workflow** with a sample project
4. **Proceed to SPEC-GX10-001 Phase 1**: Foundation Strengthening

---

## Appendix

### Useful Commands Reference

```bash
# GPU monitoring
nvidia-smi                    # GPU status
nvtop                         # Interactive GPU monitor
nvidia-smi dmon               # Continuous monitoring

# Ollama commands
ollama list                   # List models
ollama pull <model>           # Download model
ollama run <model>            # Run inference
ollama ps                     # Running models

# Docker commands
docker ps                     # Running containers
docker images                 # Available images
docker exec -it <container> bash  # Enter container
docker stats                  # Resource usage

# System monitoring
htop                          # Interactive process monitor
iotop                         # I/O monitoring
ss                            # Socket statistics
```

### Configuration Files

- **Zsh**: `~/.zshrc`
- **Git**: `~/.gitconfig`
- **Docker Compose**: `~/projects/mcp-agent-server/docker-compose.glm.yml`
- **Ollama Service**: `/etc/systemd/system/ollama.service`
- **NVIDIA Container Toolkit**: `/etc/nvidia-container-runtime/config.toml`

### Environment Variables

```bash
# CUDA
export CUDA_HOME=/usr/local/cuda
export PATH=$CUDA_HOME/bin:$PATH
export LD_LIBRARY_PATH=$CUDA_HOME/lib64:$LD_LIBRARY_PATH

# Docker
export DOCKER_BUILDKIT=1

# Ollama
export OLLAMA_HOST=0.0.0.0
export OLLAMA_PORT=11434
```

---

**Manual Version**: 1.0.0
**Last Updated**: 2025-01-31
**Maintained By**: mcp-agent-server project team
