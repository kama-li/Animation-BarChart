import cv2
import numpy as np


def zoom_frame(frame, zoom):
    """
    Zoom around center with fixed output size.
    """
    h, w = frame.shape[:2]

    zoom = max(1.0, float(zoom))

    new_w = int(w * zoom)
    new_h = int(h * zoom)

    resized = cv2.resize(
        frame,
        (new_w, new_h),
        interpolation=cv2.INTER_LINEAR
    )

    # center crop
    x = (new_w - w) // 2
    y = (new_h - h) // 2

    cropped = resized[y:y + h, x:x + w]

    # safety resize (ensures no drift artifacts)
    return cv2.resize(
        cropped,
        (w, h),
        interpolation=cv2.INTER_LINEAR
    )


def apply_zoom_video(input_path, output_path, target_fps=60):
    """
    Stable CFR zoom pipeline (prevents duration drift).
    """

    cap = cv2.VideoCapture(str(input_path))

    # FORCE fps (do NOT trust file metadata)
    fps = target_fps

    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    out = cv2.VideoWriter(
        str(output_path),
        fourcc,
        fps,
        (w, h)
    )

    if not cap.isOpened():
        raise RuntimeError("Cannot open input video")

    frame_idx = 0

    # zoom ends at 90% of animation
    zoom_end_frame = int(total_frames * 0.9)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # ========================================================
        # FIXED TIMELINE (NO DRIFT)
        # ========================================================

        t = frame_idx / max(zoom_end_frame, 1)
        t = min(max(t, 0.0), 1.0)

        # smooth easing (cinematic feel)
        t = t * t * (3 - 2 * t)

        # zoom: 1.19 → 1.0
        zoom = 1.19 - 0.19 * t

        frame = zoom_frame(frame, zoom)

        out.write(frame)
        frame_idx += 1

    cap.release()
    out.release()

    print(f"ZOOM DONE: {output_path}")
    print(f"Frames: {frame_idx}, FPS forced: {fps}")
