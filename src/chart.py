import os
import cv2
import numpy as np
import matplotlib.pyplot as plt


class AnimationChart:

    def __init__(self, image_path, data):
        self.image_path = image_path
        self.data = data
        self.bars = None

    def build(self, labels=None):

        # =========================
        # FIGURE
        # =========================

        fig = plt.figure(
            figsize=(16, 9),
            facecolor="black"
        )

        fig.patch.set_facecolor("black")

        # =========================
        # BACKGROUND
        # =========================

        if (
            self.image_path
            and os.path.exists(str(self.image_path))
        ):

            background = plt.imread(str(self.image_path))

            if background.max() <= 1:
                background = (
                    background * 255
                ).astype(np.uint8)

        else:

            background = np.zeros(
                (720, 1280, 3),
                dtype=np.uint8
            )

        fig_h, fig_w = (
            fig.get_size_inches()
            * fig.dpi
        ).astype(int)

        background = cv2.resize(
            background,
            (fig_w, fig_h),
            interpolation=cv2.INTER_LINEAR
        )

        background = cv2.GaussianBlur(
            background,
            (41, 41),
            0
        )

        bg_ax = fig.add_axes(
            [0, 0, 1, 1],
            zorder=0
        )

        bg_ax.imshow(
            background,
            aspect="auto"
        )

        bg_ax.axis("off")

        # =========================
        # MAIN AXIS
        # =========================

        ax = fig.add_axes(
            [0.25, 0.20, 0.50, 0.50],
            zorder=2
        )

        ax.patch.set_alpha(0)

        # =========================
        # DATA
        # =========================

        values = np.asarray(
            self.data.values,
            dtype=float
        )

        if labels is None:
            labels = self.data.labels

        n = len(values)

        y_pos = np.arange(n)

        # =========================
        # AXES
        # =========================

        ax.set_xlim(
            0,
            values.max() * 0.9
        )

        ax.set_ylim(
            -0.5,
            n - 0.5
        )

        ax.invert_yaxis()

        ax.set_xticks([])
        ax.set_yticks([])

        ax.set_frame_on(False)

        # =========================
        # BARS
        # =========================

        self.bars = ax.barh(
            y_pos,
            np.zeros(n),
            height=0.7,
            color="#e1e6ee",
            edgecolor="#eaeef5",
            linewidth=0.4
        )

       

        self.data.bars = self.bars

        print(
            f"CHART READY ({n} bars)"
        )

        return fig, ax