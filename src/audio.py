import subprocess
from pathlib import Path
import src.config as config


class AudioMerger:
    """
    Merge audio into video with automatic fade-out
    based on project animation config (frames/FPS).
    """

    def __init__(self, ffmpeg_path="ffmpeg"):
        self.ffmpeg = ffmpeg_path

    def merge_audio(self, video_path, audio_path, output_path):

        video_path = Path(video_path) if video_path else None
        audio_path = Path(audio_path) if audio_path else None
        output_path = Path(output_path)

        # =====================================================
        # FILE CHECKS
        # =====================================================

        if not video_path or not video_path.exists():
            print("Audio merge skipped: video file missing")
            return

        if not audio_path or not audio_path.exists():
            print("Audio merge skipped: audio file missing")
            return

        # =====================================================
        # TIME CALCULATION (FROM CONFIG)
        # =====================================================

        fps = config.FPS
        total_frames = config.TOTAL_FRAMES
        fade_frames = config.FADE_FRAMES

        duration = total_frames / fps
        fade_duration = fade_frames / fps

        fade_start = max(0, duration - fade_duration)

        # =====================================================
        # FFmpeg COMMAND
        # =====================================================

        cmd = [
            self.ffmpeg,
            "-y",

            # inputs
            "-i", str(video_path),
            "-i", str(audio_path),

            # audio fade-out
            "-filter:a", f"afade=t=out:st={fade_start}:d={fade_duration}",

            # video copy (no re-encode)
            "-c:v", "copy",

            # audio encode
            "-c:a", "aac",

            # ensure match video length
            "-shortest",

            str(output_path)
        ]

        # =====================================================
        # DEBUG OUTPUT
        # =====================================================

        print("\n=== AUDIO MERGE DEBUG ===")
        print(f"FPS: {fps}")
        print(f"TOTAL DURATION: {duration:.2f}s")
        print(f"FADE START: {fade_start:.2f}s")
        print(f"FADE DURATION: {fade_duration:.2f}s")
        print("========================\n")

        # =====================================================
        # EXECUTE
        # =====================================================

        try:
            subprocess.run(cmd, check=True)
            print(f"Audio merged successfully: {output_path}")

        except subprocess.CalledProcessError as e:
            print("FFmpeg failed during audio merge")
            print("Command:", " ".join(cmd))
            print("Error:", e)