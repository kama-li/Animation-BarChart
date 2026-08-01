import os
import numpy as np
import pandas as pd


class AnimationData:

    def __init__(self, csv_path):

        if not csv_path or not os.path.exists(str(csv_path)):
            print("⚠ CSV file not found - using DEMO DATA")
            self.load_demo_data()
            return

        self.is_demo = False

        self.df = pd.read_csv(
            str(csv_path),
            sep=None,
            engine="python"
        )

        self.load_metadata()

        labels = self.df.iloc[:, 15].astype(str).to_numpy()

        values = pd.to_numeric(
            self.df.iloc[:, 16],
            errors="coerce"
        ).to_numpy()

        mask = np.isfinite(values)

        self._labels = labels[mask]
        self._values = values[mask]

        if len(self._values) == 0:
            print("⚠ No valid data in CSV - using DEMO DATA")
            self.load_demo_data()

    # =====================================================
    # METADATA
    # =====================================================

    def set_metadata(
        self,
        title="",
        source="",
        music="",
        label="",
        background=""
    ):
        self.title = title
        self.source = source
        self.music = music
        self.label = label
        self.background = background

    # =====================================================
    # DEMO DATA
    # =====================================================

    def load_demo_data(self):

        self.is_demo = True

        self.set_metadata(
            title="Demo data",
            source="Data source: Demo data",
            label="VALUE"
        )

        self._labels = np.array([
            "Item A",
            "Item B",
            "Item C",
            "Item D"
        ])

        self._values = np.array(
            [100, 75, 50, 25],
            dtype=float
        )

    # =====================================================
    # CSV HELPERS
    # =====================================================

    def safe_text(self, column, prefix=""):

        if self.df.shape[1] <= column:
            return ""

        value = str(self.df.iloc[0, column]).strip()

        if value.lower() in ("", "nan", "none"):
            return ""

        return prefix + value

    def load_metadata(self):

        self.set_metadata(
            title=self.safe_text(11),
            source=self.safe_text(12, "Data source: "),
            music=self.safe_text(17, "Music source: "),
            label=self.safe_text(14),
            background=self.safe_text(18)
        )

    # =====================================================
    # PROPERTIES
    # =====================================================

    @property
    def values(self):
        return self._values

    @property
    def labels(self):
        return self._labels