# File Structure

## Core Files

### `dubtrim_auto.py` (12 KB)
Main automation script. Connects to Pro Tools, exports audio, processes with VAD, imports back.

**Key features:**
- PyPTSL integration for Pro Tools automation
- Automatic export/import workflow
- Batch processing support
- Error handling and logging

### `requirements.txt` (124 bytes)
Python dependencies list for pip installation.

**Includes:**
- torch, torchaudio (ML framework)
- librosa, soundfile, pydub (audio processing)
- pyyaml (configuration)
- py-ptsl (Pro Tools automation)

## Bridge Directory

### `bridge/audio_bridge.py`
Python bridge between Pro Tools and VAD pipeline. Processes audio files using Silero VAD.

**Functions:**
- Load/save audio files
- Run VAD detection
- Merge speech segments
- Apply fades (trim or mute mode)

### `bridge/README.md`
Documentation for the audio bridge module.

### `bridge/ml_inference.py`
ML inference utilities (if present).

## Scripts

### `setup.sh` (1.8 KB)
Automated setup script. Creates virtual environment and installs dependencies.

**Usage:** `./setup.sh`

### `run.sh` (417 bytes)
Quick run script. Activates venv and runs dubtrim_auto.py with arguments.

**Usage:** `./run.sh [options]`

## Documentation

### `QUICKSTART.md` (1.2 KB)
2-minute quick start guide. Get running immediately.

### `README.md` (4.5 KB)
Complete documentation including:
- Features overview
- Installation instructions
- Usage examples
- Troubleshooting
- Performance metrics

### `INSTALL.md` (3.4 KB)
Detailed installation guide with:
- Prerequisites
- Step-by-step installation
- Troubleshooting common issues
- System requirements

### `FILES.md` (this file)
Description of all files in the project.

## Dependencies (Not Included)

These are installed by `setup.sh`:

### Python Packages
- **torch** (~200 MB) - PyTorch ML framework
- **torchaudio** (~50 MB) - Audio processing for PyTorch
- **librosa** (~10 MB) - Audio analysis
- **soundfile** (~5 MB) - Audio file I/O
- **pydub** (~1 MB) - Audio manipulation
- **pyyaml** (~1 MB) - YAML configuration
- **py-ptsl** (~1 MB) - Pro Tools automation

### External Dependencies
- **dubtrim_poc** (sibling directory) - VAD processing modules
  - `audio_io` - Audio loading/saving
  - `vad_engine` - Silero VAD model
  - `segment_utils` - Segment merging
  - `fade_process` - Audio processing with fades
  - `config_loader` - Configuration management

## Generated Files (After Setup)

### `venv/` (directory)
Python virtual environment created by setup.sh. Contains all installed packages.

**Size:** ~500 MB after installation

## Total Size

- **Before setup:** ~20 KB (just the scripts)
- **After setup:** ~500 MB (with dependencies)

## What's NOT Included

These files are in the parent directory but not needed for the final implementation:

- `dubtrim_ptsl.py` - Older PTSL implementation (superseded)
- `dubtrim_simple.py` - Connection test script
- `test_ptsl_connection.py` - Testing utilities
- `process_audio.sh` - Manual processing script
- `ptsl/` - JavaScript PTSL scripts (alternative approach)
- `DubTrimTest/` - AAX plugin source (requires PACE signing)
- `docs/` - Development documentation
- Various markdown files - Development notes

## Minimal Required Files

To run the automation, you only need:

1. `dubtrim_auto.py` - Main script
2. `bridge/audio_bridge.py` - VAD processing
3. `requirements.txt` - Dependencies list
4. Access to `dubtrim_poc/` - VAD modules (sibling directory)

The scripts (`setup.sh`, `run.sh`) and documentation are for convenience.

---

**This folder contains everything needed for production use.** 🎯
