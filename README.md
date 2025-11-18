# DubTrim VAD - Pro Tools Automation

Fully automated Voice Activity Detection (VAD) processing for Pro Tools using PyPTSL.

## Features

✅ **Fully Automated** - Select audio in Pro Tools, run script, done  
✅ **Export** - Automatically exports selected audio  
✅ **VAD Processing** - Silero VAD model removes silence  
✅ **Import** - Automatically imports back to new tracks  
✅ **Production Ready** - No manual steps required  

## Requirements

- **Pro Tools** 2023.3 or later
- **Python** 3.8+
- **macOS** (tested on macOS)

## Installation

### 1. Create Virtual Environment

```bash
cd dubtrim_vad_final
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- PyTorch & TorchAudio (ML framework)
- Librosa (audio processing)
- SoundFile & Pydub (audio I/O)
- PyPTSL (Pro Tools automation)
- PyYAML (configuration)

## Usage

### Basic Workflow

1. **Open Pro Tools** with your session
2. **Select audio region(s)** you want to process (use I-beam or select clips)
3. **Run the script:**

```bash
cd dubtrim_vad_final
source venv/bin/activate
python dubtrim_auto.py
```

4. **Done!** New tracks appear with `_VAD` suffix

### Processing Options

```bash
# Default (trim mode, threshold 0.5)
python dubtrim_auto.py

# Custom settings
python dubtrim_auto.py --mode trim --threshold 0.5 --fade-duration 100

# Verbose output
python dubtrim_auto.py --verbose
```

### Options

- `--mode trim|mute` - Processing mode (default: trim)
  - **trim**: Removes silence, shortens audio
  - **mute**: Keeps timeline, mutes silence
- `--threshold 0.0-1.0` - VAD sensitivity (default: 0.5)
  - Lower = more sensitive (catches quiet speech)
  - Higher = less sensitive (only loud speech)
- `--fade-duration MS` - Fade length in milliseconds (default: 100)

## Examples

### Clean Podcast
```bash
python dubtrim_auto.py --mode trim --threshold 0.5
```

### Quiet Interview
```bash
python dubtrim_auto.py --threshold 0.3 --fade-duration 150
```

### Dialogue with Music (Keep Timing)
```bash
python dubtrim_auto.py --mode mute --threshold 0.6
```

## How It Works

1. **Connects** to Pro Tools via PyPTSL API
2. **Detects** timeline selection and selected tracks
3. **Exports** audio to session's Audio Files folder
4. **Processes** with Silero VAD model via `bridge/audio_bridge.py`
5. **Imports** processed audio back to new tracks
6. **Cleans up** temporary files

## Project Structure

```
dubtrim_vad_final/
├── dubtrim_auto.py       # Main automation script
├── bridge/
│   └── audio_bridge.py   # VAD processing bridge
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## Dependencies

The script requires access to the `dubtrim_poc` module (sibling directory) for VAD processing:
- `audio_io` - Audio loading/saving
- `vad_engine` - Silero VAD model
- `segment_utils` - Segment merging
- `fade_process` - Audio processing with fades

## Performance

| Audio Length | Processing Time |
|--------------|-----------------|
| 2 minutes    | ~10 seconds     |
| 10 minutes   | ~40 seconds     |
| 30 minutes   | ~2 minutes      |

## Troubleshooting

### "No timeline selection found"
**Solution:** Make a selection in Pro Tools (I-beam or select clips)

### "No audio tracks found"
**Solution:** Select audio tracks or make selection on audio tracks

### Connection fails
**Solution:**
1. Ensure Pro Tools is running
2. Ensure a session is open
3. Restart Pro Tools if needed

### Import fails
**Solution:** Processed files are saved in session's Audio Files folder. Import manually if needed.

## Tips

1. **Test with short clips first** - Verify settings before processing long audio
2. **Adjust threshold** - Lower for quiet speech, higher for noisy environments
3. **Use trim mode** - For most voice cleanup tasks
4. **Use mute mode** - When you need to preserve timing
5. **Longer fades** - For music or singing (200ms+)

## What's Different from Manual Workflow

**Before (Manual):**
1. Export from Pro Tools (30 sec)
2. Run Python script (10 sec)
3. Import back to Pro Tools (30 sec)
**Total: ~70 seconds per clip**

**Now (Automated):**
1. Select in Pro Tools
2. Run `python dubtrim_auto.py`
**Total: ~10 seconds per clip (hands-off)**

## License

This project uses:
- Silero VAD model (MIT License)
- PyPTSL library
- Pro Tools via PTSL API

## Credits

- **Silero VAD**: https://github.com/snakers4/silero-vad
- **PyPTSL**: https://github.com/iluvcapra/py-ptsl
- **Pro Tools**: Avid Technology

---

**Ready to use!** Select audio in Pro Tools and run the script. 🚀
