import os
import random
import subprocess
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.patheffects as pe
from matplotlib.patches import Rectangle
import matplotlib.colors as mcolors
import matplotlib.image as mpimg


class AnimationEngine:

    def __init__(self, fig, ax, data, config):
        self.fig = fig
        self.ax = ax
        self.data = data
        self.config = config

    # =====================================================
    # BACKGROUND
    # =====================================================
    def add_background(self):

        ax_bg = self.fig.add_axes([0, 0, 1, 1])
        ax_bg.set_zorder(0)
        ax_bg.axis("off")

        bg_path = os.path.join("assets", "BACKGROUND.JPG")

        # =====================================================
        # BACKGROUND IMAGE
        # =====================================================
        if os.path.exists(bg_path):

            print("✔ BACKGROUND IMAGE FOUND")

            img = mpimg.imread(bg_path)

            ax_bg.imshow(
                img,
                aspect="auto",
                extent=[0, 1, 0, 1],
                zorder=0
            )

        # =====================================================
        # FALLBACK GRADIENT
        # =====================================================
        else:

            print("⚠ BACKGROUND IMAGE NOT FOUND")
            print("⚠ USING GRAYSCALE GRADIENT")

            gradient = np.linspace(0, 1, 512).reshape(512, 1)

            cmap = mcolors.LinearSegmentedColormap.from_list(
                "demo_gray",
                [
                    "#202020",
                    "#4d4d4d",
                    "#8a8a8a"
                ]
            )

            ax_bg.imshow(
                gradient,
                aspect="auto",
                cmap=cmap,
                origin="lower",
                extent=[0, 1, 0, 1],
                alpha=1,
                zorder=0
            )
    # =====================================================
    # RENDER
    # =====================================================
    def render(self, output_path, music_path=None):
        values = np.array(self.data.values, dtype=float)
        labels = list(self.data.labels)
        self.bars = self.data.bars

        # =====================================================
        # BASIC SETUP
        # =====================================================
        n = len(values)
        max_value = float(np.max(values))

        y_pos = np.arange(n)

        total_frames = self.config.TOTAL_FRAMES
        fps = self.config.FPS

        motion_end = self.config.BASE_FRAMES
        fade_frames = self.config.FADE_FRAMES

        duration_seconds = total_frames / fps
        fade_seconds = fade_frames / fps

        # =====================================================
        # BACKGROUND
        # =====================================================
        self.add_background()

        self.fig.patch.set_alpha(1)

        self.ax.set_zorder(2)
        self.ax.set_facecolor("none")

        self.ax.set_xlim(0, max_value * 1.5)
        self.ax.set_ylim(-0.5, n - 0.5)

        self.ax.invert_yaxis()

        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.ax.set_frame_on(False)

        # =====================================================
        # FADE OVERLAY
        # =====================================================
        fade_overlay = Rectangle(
            (0, 0),
            1,
            1,
            transform=self.fig.transFigure,
            color="black",
            alpha=0,
            zorder=10
        )

        self.fig.patches.append(fade_overlay)

        # =====================================================
        # TEXT VALUES
        # =====================================================
        title_text = str(getattr(self.data, "title", ""))
        source_text = str(getattr(self.data, "source", ""))
        music_text = str(getattr(self.data, "music", ""))
        background_text = str(getattr(self.data, "background", ""))

        # =====================================================
        # TITLE
        # =====================================================
        title = self.ax.text(
            0.5,
            1.20,
            title_text,
            transform=self.ax.transAxes,
            ha="center",
            fontsize=20,
            fontweight="bold",
            color="#a7eeea",
            alpha=0
        )

        # =====================================================
        # SOURCE
        # =====================================================
        source = self.ax.text(
            0.01,
            -0.15,
            source_text,
            transform=self.ax.transAxes,
            fontsize=9,
            color="#fffefd",
            alpha=0
        )

        # =====================================================
        # MUSIC SOURCE
        # Empty text means it will not be visible
        # =====================================================
        music_label = self.ax.text(
            0.01,
            -0.20,
            music_text,
            transform=self.ax.transAxes,
            fontsize=9,
            color="#fffefd",
            alpha=0
        )

        # =====================================================
        # BACKGROUND TEXT
        # Empty text means it will not be visible
        # =====================================================
        background = self.ax.text(
            0.01,
            -0.25,
            background_text,
            transform=self.ax.transAxes,
            fontsize=9,
            color="#fffefd",
            alpha=0
        )

     
        # =====================================================
        # VALUE / LABEL TEXTS
        # =====================================================
        value_texts = []
        label_texts = []

        for i in range(n):

            vt = self.ax.text(
                0,
                y_pos[i],
                "0",
                va="center",
                ha="left",
                fontsize=11,
                fontweight="bold",
                fontfamily="monospace",
                color="#f1eeea",
                zorder=4
            )

            vt.set_path_effects([
                pe.withStroke(
                    linewidth=1,
                    foreground="#efe6d6"
                )
            ])

            lt = self.ax.text(
                0,
                y_pos[i],
                labels[i],
                va="center",
                ha="right",
                fontsize=10,
                color="#f7f4f1",
                zorder=4
            )

            lt.set_path_effects([
                pe.withStroke(
                    linewidth=1,
                    foreground="#efe6d6"
                )
            ])

            value_texts.append(vt)
            label_texts.append(lt)

        # =====================================================
        # EASING
        # =====================================================
        def ease(t):
            return 1 - (1 - t) ** 3

        current_y = y_pos.astype(float)

        # fade starts later
        fade_start = motion_end + int(6 * fps)

        # =====================================================
        # UPDATE
        # =====================================================
        def update(frame):

            # animation progress
            t = np.clip(frame / motion_end, 0, 1)
            e = ease(t)

            current_values = values * e

            # ranking
            order = np.argsort(current_values)[::-1]

            # target positions
            target_y = np.zeros(n)

            for rank, i in enumerate(order):
                target_y[i] = rank

            # smooth movement
            current_y[:] += (target_y - current_y) * 0.15

            # =================================================
            # TEXT FADE IN
            # =================================================
            title.set_alpha(
                np.clip(frame / 60, 0, 1)
            )

            if source_text.strip():
                source.set_alpha(
                    np.clip((frame - 340) / 60, 0, 1)
                )
            else:
                source.set_alpha(0)

            if music_text.strip():
                music_label.set_alpha(
                    np.clip((frame - 540) / 60, 0, 1)
                )
            else:
                music_label.set_alpha(0)

            if background_text.strip():
                background.set_alpha(
                    np.clip((frame - 740) / 60, 0, 1)
                )
            else:
                background.set_alpha(0)

            # =================================================
            # BARS + TEXTS
            # =================================================
            for i in range(n):

                val = current_values[i]

                self.bars[i].set_width(val)

                self.bars[i].set_y(
                    current_y[i] - 0.4
                )

                value_texts[i].set_text(
                    f"{val:.2f}"
                )

                value_texts[i].set_position(
                    (
                        val + max_value * 0.01,
                        current_y[i]
                    )
                )

                label_texts[i].set_position(
                    (
                        -max_value * 0.01,
                        current_y[i]
                    )
                )

            # =================================================
            # FADE OUT
            # =================================================
            if frame > fade_start:

                t_fade = (
                    frame - fade_start
                ) / fade_frames

                fade_overlay.set_alpha(
                    np.clip(t_fade, 0, 1)
                )

        # =====================================================
        # ANIMATION
        # =====================================================
        ani = animation.FuncAnimation(
            self.fig,
            update,
            frames=total_frames,
            interval=1000 / fps,
            blit=False,
            repeat=False
        )

        temp_video = os.path.abspath("temp.mp4")

        ani.save(
            temp_video,
            writer="ffmpeg",
            fps=fps,
            dpi=self.config.DPI,
            bitrate=6000
        )

        # force final frame
        update(total_frames - 1)
        self.fig.canvas.draw()

        # =====================================================
        # NO MUSIC / MISSING MUSIC
        # =====================================================
        if (
            music_path is None
            or not os.path.exists(music_path)
        ):

            print("⚠ MUSIC FILE NOT FOUND")
            print("⚠ RENDERING WITHOUT MUSIC")

            os.replace(
                temp_video,
                output_path
            )

            print("✔ VIDEO READY:", output_path)

            return

        # =====================================================
        # AUDIO MERGE
        # =====================================================
        cmd = [
            "ffmpeg",
            "-y",
            "-i", music_path,
            "-i", temp_video,
            "-filter_complex",
            (
                f"[0:a]aloop=loop=-1:size=2e+09[a];"
                f"[a]atrim=0:{duration_seconds},"
                f"afade=t=out:"
                f"st={duration_seconds - fade_seconds}:"
                f"d={fade_seconds}[aout]"
            ),
            "-map", "1:v",
            "-map", "[aout]",
            "-t", str(duration_seconds),
            "-c:v", "copy",
            "-c:a", "aac",
            "-pix_fmt", "yuv420p",
            output_path
        ]

        subprocess.run(cmd, check=True)

        os.remove(temp_video)

        print("✔ FINAL VIDEO READY:", output_path)