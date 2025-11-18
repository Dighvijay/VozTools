# Installation Guide

## Quick Install (5 minutes)

### 1. Prerequisites

- **Pro Tools** 2023.3 or later
- **Python** 3.8 or later
- **macOS** (tested on macOS, may work on Windows with modifications)

### 2. Install Python Dependencies

```bash
cd dubtrim_vad_final

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

This will install:
- `torch` - PyTorch ML framework
- `torchaudio` - Audio processing for PyTorch
- `librosa` - Audio analysis library
- `soundfile` - Audio file I/O
- `pydub` - Audio manipulation
- `pyyaml` - YAML configuration
- `py-ptsl` - Pro Tools automation

**Installation time:** 2-3 minutes (downloads ~500MB)

### 3. Verify Installation

```bash
# Test Python bridge
python bridge/audio_bridge.py --help
```

Should show usage information.

### 4. Test Connection to Pro Tools

```bash
# Make sure Pro Tools is running with a session open
python dubtrim_auto.py --help
```

Should show script options.

## First Run

### 1. Open Pro Tools
- Launch Pro Tools
- Open or create a session
- Import or record some audio

### 2. Select Audio
- Use I-beam to select a region, or
- Click on audio clips to select them

### 3. Run Script
```bash
cd dubtrim_vad_final
source venv/bin/activate
python dubtrim_auto.py
```

### 4. Check Results
- New tracks appear with `_VAD` suffix
- Original tracks preserved
- Processed audio imported automatically

## Troubleshooting Installation

### Python Version Issues

If you get errors about Python version:

```bash
# Check Python version
python3 --version

# Should be 3.8 or later
# If not, install Python 3.8+ from python.org
```

### Virtual Environment Issues

If `venv` doesn't work:

```bash
# Install virtualenv
pip3 install virtualenv

# Create venv
python3 -m virtualenv venv

# Activate
source venv/bin/activate
```

### Dependency Installation Fails

If pip install fails:

```bash
# Upgrade pip
pip install --upgrade pip

# Try again
pip install -r requirements.txt

# If still fails, install one by one
pip install torch torchaudio
pip install librosa soundfile pydub
pip install pyyaml py-ptsl
```

### PyTorch Installation Issues

If PyTorch fails to install:

```bash
# For macOS with Apple Silicon
pip install torch torchaudio

# For macOS with Intel
pip install torch torchaudio

# For specific version
pip install torch==2.0.0 torchaudio==2.0.0
```

### py-ptsl Not Found

If py-ptsl isn't found:

```bash
# Make sure venv is activated
source venv/bin/activate

# Install directly
pip install py-ptsl

# Verify
python -c "from ptsl import open_engine; print('OK')"
```

## Uninstallation

To remove everything:

```bash
# Remove virtual environment
rm -rf venv

# Remove the folder
cd ..
rm -rf dubtrim_vad_final
```

## Updating

To update dependencies:

```bash
cd dubtrim_vad_final
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

## System Requirements

### Minimum
- **CPU**: Intel Core i5 or Apple M1
- **RAM**: 4GB
- **Disk**: 2GB free space
- **OS**: macOS 10.15+

### Recommended
- **CPU**: Intel Core i7 or Apple M1 Pro/Max
- **RAM**: 8GB+
- **Disk**: 5GB free space
- **OS**: macOS 12+

## Next Steps

After installation:
1. Read `README.md` for usage instructions
2. Try processing a short clip first
3. Adjust threshold and fade settings as needed
4. Process your full session

---

**Installation complete!** You're ready to automate VAD processing in Pro Tools. 🎉
