# Quick Start - 2 Minutes to First Run

## Install (One Time)

```bash
cd dubtrim_vad_final
./setup.sh
```

Wait 2-3 minutes for dependencies to install.

## Use

### Every Time You Want to Process Audio:

1. **Open Pro Tools** with your session
2. **Select audio** (I-beam or click clips)
3. **Run:**
   ```bash
   ./run.sh
   ```

That's it! New tracks appear with `_VAD` suffix.

## Options

```bash
# Default settings
./run.sh

# Quiet speech (more sensitive)
./run.sh --threshold 0.3

# Keep timeline (mute instead of trim)
./run.sh --mode mute

# Custom fade duration
./run.sh --fade-duration 200

# All options
./run.sh --mode trim --threshold 0.5 --fade-duration 100
```

## What It Does

1. Exports selected audio from Pro Tools
2. Processes with VAD (removes silence)
3. Imports back to new tracks
4. All automatic!

## Troubleshooting

**"No timeline selection found"**
→ Select audio in Pro Tools first

**"Connection failed"**
→ Make sure Pro Tools is running with a session open

**"Command not found"**
→ Run `chmod +x setup.sh run.sh` first

## Need Help?

- Full docs: `README.md`
- Installation: `INSTALL.md`
- Bridge info: `bridge/README.md`

---

**Ready!** Open Pro Tools, select audio, run `./run.sh` 🚀
