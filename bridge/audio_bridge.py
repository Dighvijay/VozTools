#!/usr/bin/env python3
"""
audio_bridge.py

Bridge between AAX plugin and Python ML pipeline.
This script allows the C++ plugin to call the existing DubTrim VAD pipeline.

Usage:
    python audio_bridge.py input.wav output.wav [--mode trim] [--fade 50]
"""

import sys
import os
import argparse
from pathlib import Path

# Add dubtrim_poc to path (sibling directory)
DUBTRIM_PATH = Path(__file__).parent.parent.parent / "dubtrim_poc"
sys.path.insert(0, str(DUBTRIM_PATH))

try:
    from audio_io import load_audio, save_audio
    from vad_engine import VADEngine
    from segment_utils import merge_segments
    from fade_process import process_audio
    from config_loader import load_config
except ImportError as e:
    print(f"Error: Could not import DubTrim modules: {e}", file=sys.stderr)
    print(f"Make sure dubtrim_poc is at: {DUBTRIM_PATH}", file=sys.stderr)
    sys.exit(1)


def process_audio_file(
    input_path: str,
    output_path: str,
    mode: str = "trim",
    fade_ms: int = 50,
    threshold: float = 0.3,
    device: str = "cpu"
) -> dict:
    """
    Process audio file using DubTrim VAD pipeline.
    
    Args:
        input_path: Path to input WAV file
        output_path: Path to output WAV file
        mode: Processing mode ('trim' or 'mute')
        fade_ms: Fade duration in milliseconds
        threshold: Speech detection threshold
        device: Device to run on ('cpu' or 'cuda')
    
    Returns:
        Dictionary with processing statistics
    """
    print(f"Processing: {input_path}")
    print(f"Mode: {mode}, Fade: {fade_ms}ms, Threshold: {threshold}")
    
    # Load audio
    audio, sr = load_audio(input_path)
    print(f"Loaded: {len(audio)} samples at {sr} Hz")
    
    # Initialize VAD
    vad = VADEngine(device=device, threshold=threshold)
    vad.load_model()
    
    # Detect speech segments
    segments = vad.detect_speech_segments(audio, sr)
    print(f"Detected {len(segments)} speech segments")
    
    if not segments:
        print("Warning: No speech detected")
        # Save silence
        save_audio(output_path, audio * 0, sr)
        return {
            "segments": 0,
            "input_duration": len(audio) / sr,
            "output_duration": 0
        }
    
    # Merge close segments
    merged = merge_segments(segments, sr=sr, min_gap_ms=200)
    print(f"Merged to {len(merged)} segments")
    
    # Process with fades
    processed = process_audio(audio, merged, sr, fade_ms=fade_ms, mode=mode)
    
    # Save output
    save_audio(output_path, processed, sr)
    print(f"Saved: {output_path}")
    
    # Return stats
    return {
        "segments": len(merged),
        "input_duration": len(audio) / sr,
        "output_duration": len(processed) / sr,
        "mode": mode
    }


def main():
    parser = argparse.ArgumentParser(
        description="Audio processing bridge for AAX plugin"
    )
    parser.add_argument("input", help="Input WAV file")
    parser.add_argument("output", help="Output WAV file")
    parser.add_argument("--mode", default="trim", choices=["trim", "mute"],
                        help="Processing mode")
    parser.add_argument("--fade", type=int, default=50,
                        help="Fade duration in ms")
    parser.add_argument("--threshold", type=float, default=0.3,
                        help="Speech detection threshold (0-1)")
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"],
                        help="Device to run on")
    
    args = parser.parse_args()
    
    # Verify input exists
    if not os.path.exists(args.input):
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)
    
    try:
        # Process audio
        stats = process_audio_file(
            args.input,
            args.output,
            mode=args.mode,
            fade_ms=args.fade,
            threshold=args.threshold,
            device=args.device
        )
        
        # Print summary
        print("\n" + "="*50)
        print("Processing Complete")
        print("="*50)
        print(f"Segments detected: {stats['segments']}")
        print(f"Input duration: {stats['input_duration']:.2f}s")
        print(f"Output duration: {stats['output_duration']:.2f}s")
        print(f"Mode: {stats['mode']}")
        print("="*50)
        
        sys.exit(0)
        
    except Exception as e:
        print(f"Error processing audio: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
