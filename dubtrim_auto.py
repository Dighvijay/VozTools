#!/usr/bin/env python3
"""
DubTrim VAD - Fully Automated Pro Tools Integration

Select clips in Pro Tools, run this script, and it automatically:
1. Exports selected clips
2. Processes with VAD
3. Imports back to new tracks

Usage:
    python dubtrim_auto.py [--mode trim|mute] [--threshold 0.5] [--fade-duration 100]
"""

import os
import sys
import argparse
import tempfile
import subprocess
import logging
from pathlib import Path
from typing import List

try:
    from ptsl import open_engine
    from ptsl import ops
    from ptsl.PTSL_pb2 import (
        ExportFileType,
        BitDepth,
        ExportFormat,
        TrackType,
        TrackFormat,
        SpotLocationType,
        TrackOffsetOptions,
        MediaDestination,
        MediaLocation,
        AudioOperations,
        ImportType,
    )
    import ptsl.PTSL_pb2 as pt
except ImportError as e:
    print("❌ Error: py-ptsl not installed")
    print("Install with: pip install py-ptsl")
    sys.exit(1)

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s: %(message)s'
)
logger = logging.getLogger(__name__)


class DubTrimAuto:
    """Fully automated DubTrim VAD processing"""
    
    def __init__(self, mode="trim", threshold=0.5, fade_duration=100):
        self.mode = mode
        self.threshold = threshold
        self.fade_duration = fade_duration
        self.temp_dir = Path(tempfile.mkdtemp(prefix="dubtrim_"))
        
    def process(self):
        """Main processing workflow"""
        
        print("=" * 70)
        print("DubTrim VAD - Automated Processing")
        print("=" * 70)
        print(f"Mode: {self.mode}")
        print(f"Threshold: {self.threshold}")
        print(f"Fade Duration: {self.fade_duration}ms")
        print("=" * 70)
        print()
        
        try:
            with open_engine(
                company_name="DubTrim",
                application_name="VAD Auto"
            ) as engine:
                
                # Get session info
                session_name = engine.session_name()
                logger.info(f"Connected to: {session_name}")
                
                # Get timeline selection
                start, end = engine.get_timeline_selection()
                if not start or not end or start == end:
                    print("⚠️  No timeline selection found")
                    print("   Please select audio region(s) in Pro Tools")
                    return
                
                logger.info(f"Selection: {start} to {end}")
                
                # Get selected tracks
                tracks = engine.track_list()
                selected_tracks = [t for t in tracks if hasattr(t, 'is_selected') and t.is_selected]
                
                if not selected_tracks:
                    # Try to process all audio tracks in selection
                    selected_tracks = [t for t in tracks if t.type in [2, 3]]  # Audio track types
                
                if not selected_tracks:
                    print("⚠️  No audio tracks found")
                    return
                
                logger.info(f"Processing {len(selected_tracks)} track(s)")
                
                # Process each track
                for track in selected_tracks:
                    self._process_track(engine, track, start, end)
                
                print()
                print("=" * 70)
                print(f"✅ Processed {len(selected_tracks)} track(s) successfully!")
                print("=" * 70)
                print()
                print("📁 Processed files are in your session's Audio Files folder")
                print("📥 To import: File → Import → Audio → Select the _VAD.wav file(s)")
                print()
                
        except Exception as e:
            logger.error(f"Error: {e}")
            import traceback
            traceback.print_exc()
            raise
        
        finally:
            self._cleanup()
    
    def _process_track(self, engine, track, start, end):
        """Process a single track"""
        
        track_name = track.name
        print(f"\n📍 Processing: {track_name}")
        
        # Create temp files
        input_file = self.temp_dir / f"{track_name}_input.wav"
        output_file = self.temp_dir / f"{track_name}_output.wav"
        
        try:
            # 1. Export audio from this track
            print(f"   ⬇️  Exporting...")
            self._export_track_selection(engine, track_name, input_file)
            
            if not input_file.exists():
                logger.warning(f"   ⚠️  Export failed, skipping")
                return
            
            # 2. Process with VAD
            print(f"   🔧 Processing with VAD...")
            self._run_vad(input_file, output_file)
            
            if not output_file.exists():
                logger.warning(f"   ⚠️  Processing failed, skipping")
                return
            
            # 3. Import back to new track
            print(f"   ⬆️  Importing to new track...")
            new_track_name = f"{track_name}_VAD"
            self._import_audio(engine, output_file, new_track_name)
            
            print(f"   ✅ Complete: {new_track_name}")
            
        except Exception as e:
            logger.error(f"   ❌ Failed: {e}")
    
    def _export_track_selection(self, engine, track_name, output_file: Path):
        """Export selected region from track"""
        
        try:
            # Select all clips on this track
            engine.select_all_clips_on_track(track_name)
            
            # Export selected clips
            # Pro Tools on macOS needs HFS-style path (with colons, not slashes)
            # Convert POSIX path to HFS path
            posix_path = str(output_file.parent.resolve())
            
            # For macOS, convert /path/to/folder to Macintosh HD:path:to:folder:
            # Simple approach: use the session's audio files folder instead
            session_path = engine.session_path()
            session_dir = Path(session_path).parent
            audio_files_dir = session_dir / "Audio Files"
            audio_files_dir.mkdir(exist_ok=True)
            
            # Convert to HFS path format (must end with colon)
            hfs_path = str(audio_files_dir).replace('/', ':')
            if not hfs_path.startswith('Macintosh HD:'):
                # Add volume name
                hfs_path = 'Macintosh HD:' + hfs_path.lstrip(':')
            if not hfs_path.endswith(':'):
                hfs_path += ':'
            
            logger.debug(f"Export path: {hfs_path}")
            
            engine.export_clips_as_files(
                path=hfs_path,
                ftype=ExportFileType.WAV,
                bit_depth=BitDepth.Bit24
            )
            
            # Find the exported file in audio files folder
            exported_files = list(audio_files_dir.glob("*.wav"))
            if exported_files:
                # Use the most recent file
                latest = max(exported_files, key=lambda p: p.stat().st_mtime)
                # Copy to our temp location
                import shutil
                shutil.copy2(latest, output_file)
                # Optionally delete the exported file
                latest.unlink()
            
        except Exception as e:
            logger.warning(f"Export error: {e}")
            raise
    
    def _run_vad(self, input_file: Path, output_file: Path):
        """Run VAD processing"""
        
        venv_python = Path(__file__).parent / "venv" / "bin" / "python3"
        bridge_script = Path(__file__).parent / "bridge" / "audio_bridge.py"
        
        cmd = [
            str(venv_python),
            str(bridge_script),
            str(input_file),
            str(output_file),
            "--mode", self.mode,
            "--fade", str(self.fade_duration),
            "--threshold", str(self.threshold),
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode != 0:
            raise RuntimeError(f"VAD failed: {result.stderr}")
    
    def _import_audio(self, engine, audio_file: Path, track_name: str):
        """Import processed audio to new track"""
        
        try:
            # Copy to session's Audio Files folder for import
            session_path = engine.session_path()
            session_dir = Path(session_path).parent
            audio_files_dir = session_dir / "Audio Files"
            audio_files_dir.mkdir(exist_ok=True)
            
            # Copy file to audio files folder
            import shutil
            import_file = audio_files_dir / f"{track_name}.wav"
            shutil.copy2(audio_file, import_file)
            
            logger.debug(f"Copied to: {import_file}")
            
            # Import audio file using direct operation call with session_path
            # The engine.import_audio method is missing the session_path parameter
            location_data = pt.SpotLocationData(
                location_type=SpotLocationType.Start,
                location_options=TrackOffsetOptions.TimeCode,
                location_value=None
            )
            audio_data = pt.AudioData(
                file_list=[str(import_file)],
                destination_path=None,
                audio_operations=AudioOperations.AOperations_Default,
                audio_destination=MediaDestination.MD_NewTrack,
                audio_location=MediaLocation.ML_SessionStart,
                location_data=location_data
            )
            op = ops.Import(
                session_path=session_path,  # This is the missing parameter!
                import_type=ImportType.Audio,
                audio_data=audio_data
            )
            engine.client.run(op)
            
            # Try to rename the newly created track
            try:
                tracks = engine.track_list()
                if tracks:
                    # The last track should be the newly imported one
                    last_track = tracks[-1]
                    if last_track.name != track_name:
                        engine.rename_target_track(last_track.name, track_name)
            except:
                pass  # Renaming is optional
            
        except Exception as e:
            logger.warning(f"Import error: {e}")
            logger.info(f"   ✅ Processed file ready: {import_file}")
            logger.info(f"   📥 Import in Pro Tools: File → Import → Audio → {import_file.name}")
            print(f"   💡 The file is in your session's Audio Files folder")
    
    def _cleanup(self):
        """Clean up temp files"""
        try:
            import shutil
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                logger.debug(f"Cleaned up: {self.temp_dir}")
        except:
            pass


def main():
    parser = argparse.ArgumentParser(
        description="DubTrim VAD - Automated Pro Tools Processing"
    )
    parser.add_argument(
        "--mode",
        choices=["trim", "mute"],
        default="trim",
        help="Processing mode (default: trim)"
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.5,
        help="VAD threshold 0.0-1.0 (default: 0.5)"
    )
    parser.add_argument(
        "--fade-duration",
        type=int,
        default=100,
        help="Fade duration in ms (default: 100)"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Verbose logging"
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    processor = DubTrimAuto(
        mode=args.mode,
        threshold=args.threshold,
        fade_duration=args.fade_duration
    )
    
    processor.process()


if __name__ == "__main__":
    main()
