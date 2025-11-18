#!/usr/bin/env python3
"""
ml_inference.py

Direct ML inference interface for AAX plugin.
Provides a simple API for calling VAD from C++.

This can be called via:
1. System call from C++
2. Python C extension
3. Shared library (ctypes)
"""

import sys
import numpy as np
from pathlib import Path

# Add dubtrim_poc to path
DUBTRIM_PATH = Path(__file__).parent.parent / "dubtrim_poc"
sys.path.insert(0, str(DUBTRIM_PATH))

from vad_engine import VADEngine
from segment_utils import merge_segments


class MLInferenceEngine:
    """
    ML inference engine for VAD processing.
    Designed to be called from C++ plugin.
    """
    
    def __init__(self, device: str = "cpu", threshold: float = 0.3):
        """
        Initialize inference engine.
        
        Args:
            device: 'cpu' or 'cuda'
            threshold: Speech detection threshold (0-1)
        """
        self.device = device
        self.threshold = threshold
        self.vad = None
        
    def load_model(self):
        """Load VAD model into memory."""
        if self.vad is None:
            self.vad = VADEngine(device=self.device, threshold=self.threshold)
            self.vad.load_model()
            print(f"VAD model loaded on {self.device}")
    
    def detect_speech(
        self,
        audio: np.ndarray,
        sample_rate: int,
        min_gap_ms: int = 200
    ) -> list:
        """
        Detect speech segments in audio.
        
        Args:
            audio: Audio samples as numpy array
            sample_rate: Sample rate in Hz
            min_gap_ms: Minimum gap to keep segments separate
        
        Returns:
            List of dicts with 'start' and 'end' in samples
        """
        if self.vad is None:
            self.load_model()
        
        # Detect segments
        segments = self.vad.detect_speech_segments(audio, sample_rate)
        
        # Merge close segments
        min_gap_samples = int(sample_rate * min_gap_ms / 1000)
        merged = merge_segments(segments, min_gap_samples=min_gap_samples)
        
        return merged
    
    def apply_fade_envelope(
        self,
        audio: np.ndarray,
        segments: list,
        sample_rate: int,
        fade_samples: int = 2400  # ~50ms at 48kHz
    ) -> np.ndarray:
        """
        Apply fade-in/fade-out at speech boundaries.
        
        Args:
            audio: Input audio
            segments: Speech segments
            sample_rate: Sample rate
            fade_samples: Fade duration in samples
        
        Returns:
            Processed audio with fades
        """
        output = np.zeros_like(audio)
        
        for seg in segments:
            start = seg['start']
            end = seg['end']
            
            # Extract segment
            segment_audio = audio[start:end].copy()
            
            # Apply fade-in
            fade_in_len = min(fade_samples, len(segment_audio) // 2)
            fade_in = np.linspace(0, 1, fade_in_len)
            segment_audio[:fade_in_len] *= fade_in
            
            # Apply fade-out
            fade_out_len = min(fade_samples, len(segment_audio) // 2)
            fade_out = np.linspace(1, 0, fade_out_len)
            segment_audio[-fade_out_len:] *= fade_out
            
            # Copy to output
            output[start:end] = segment_audio
        
        return output
    
    def process_buffer(
        self,
        audio: np.ndarray,
        sample_rate: int,
        mode: str = "mute",
        fade_ms: int = 50
    ) -> np.ndarray:
        """
        Complete processing pipeline.
        
        Args:
            audio: Input audio buffer
            sample_rate: Sample rate
            mode: 'trim' or 'mute'
            fade_ms: Fade duration in ms
        
        Returns:
            Processed audio
        """
        # Detect speech
        segments = self.detect_speech(audio, sample_rate)
        
        if not segments:
            # No speech detected
            if mode == "mute":
                return np.zeros_like(audio)
            else:
                return audio[:0]  # Empty array
        
        # Calculate fade samples
        fade_samples = int(sample_rate * fade_ms / 1000)
        
        if mode == "mute":
            # Keep timeline, mute silence
            return self.apply_fade_envelope(audio, segments, sample_rate, fade_samples)
        else:
            # Trim mode: concatenate segments
            processed_segments = []
            for seg in segments:
                start = seg['start']
                end = seg['end']
                segment = audio[start:end].copy()
                
                # Apply fades
                fade_in_len = min(fade_samples, len(segment) // 2)
                fade_in = np.linspace(0, 1, fade_in_len)
                segment[:fade_in_len] *= fade_in
                
                fade_out_len = min(fade_samples, len(segment) // 2)
                fade_out = np.linspace(1, 0, fade_out_len)
                segment[-fade_out_len:] *= fade_out
                
                processed_segments.append(segment)
            
            return np.concatenate(processed_segments)


# Global inference engine (for C++ to reuse)
_global_engine = None


def get_inference_engine(device: str = "cpu", threshold: float = 0.3):
    """Get or create global inference engine."""
    global _global_engine
    if _global_engine is None:
        _global_engine = MLInferenceEngine(device=device, threshold=threshold)
        _global_engine.load_model()
    return _global_engine


def process_audio_buffer(
    audio_data: bytes,
    sample_rate: int,
    mode: str = "mute",
    fade_ms: int = 50
) -> bytes:
    """
    Process audio buffer (for C++ FFI).
    
    Args:
        audio_data: Raw audio bytes (float32)
        sample_rate: Sample rate
        mode: 'trim' or 'mute'
        fade_ms: Fade duration
    
    Returns:
        Processed audio as bytes
    """
    # Convert bytes to numpy array
    audio = np.frombuffer(audio_data, dtype=np.float32)
    
    # Get inference engine
    engine = get_inference_engine()
    
    # Process
    processed = engine.process_buffer(audio, sample_rate, mode, fade_ms)
    
    # Convert back to bytes
    return processed.astype(np.float32).tobytes()


if __name__ == "__main__":
    # Test the inference engine
    print("Testing ML Inference Engine...")
    
    # Create test audio (1 second at 48kHz)
    sr = 48000
    duration = 1.0
    test_audio = np.random.randn(int(sr * duration)).astype(np.float32) * 0.1
    
    # Initialize engine
    engine = MLInferenceEngine(device="cpu", threshold=0.3)
    engine.load_model()
    
    # Detect speech
    segments = engine.detect_speech(test_audio, sr)
    print(f"Detected {len(segments)} speech segments")
    
    # Process
    processed = engine.process_buffer(test_audio, sr, mode="mute")
    print(f"Processed: {len(test_audio)} -> {len(processed)} samples")
    
    print("✓ ML Inference Engine working")
