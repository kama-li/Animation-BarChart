import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src import config
from src.data_loader import AnimationData
from src.chart import AnimationChart
from src.animation_engine import AnimationEngine
from src.audio import AudioMerger
from src.zoom_video import apply_zoom_video


def main():

    # =========================
    # LOAD DATA
    # =========================
    data = AnimationData(config.CSV_FILE)

    # =========================
    # BUILD BAR CHART
    # =========================
    chart = AnimationChart(
        config.BACKGROUND_IMAGE,
        data
    )

    fig, ax = chart.build(
        labels=data.labels
    )

    # =========================
    # ENGINE
    # =========================
    engine = AnimationEngine(
        fig,
        ax,
        data,
        config
    )

    raw_video = config.VIDEO_OUTPUT
    zoom_video = config.VIDEO_ZOOM_OUTPUT
    final_video = config.FINAL_OUTPUT

    print("Rendering animation...")
    engine.render(raw_video)
    print("RAW DONE:", raw_video)

    print("Applying zoom...")
    apply_zoom_video(raw_video, zoom_video)
    print("ZOOM DONE:", zoom_video)

    print("Merging audio...")
    merger = AudioMerger(config.FFMPEG_PATH)

    merger.merge_audio(
        zoom_video,
        config.AUDIO_FILE,
        final_video
    )

    print("FINAL DONE:", final_video)


if __name__ == "__main__":
    main()