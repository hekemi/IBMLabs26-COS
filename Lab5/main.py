import argparse
import os
import time
from typing import Union
import cv2
import numpy as np
def parse_source(value: str) -> Union[int, str]:
    """Convert numeric source strings to camera indices."""
    try:
        return int(value)
    except ValueError:
        return value
def transform_frame(frame: np.ndarray, mode: str) -> np.ndarray:
    """Apply the selected transformation to a frame."""
    if mode == "grayscale":
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    if mode == "blur":
        return cv2.GaussianBlur(frame, (9, 9), 0)
    if mode == "edges":
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 100, 200)
        return cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    raise ValueError(f"Unknown transformation: {mode}")
def main() -> int:
    parser = argparse.ArgumentParser(
        description="Read a camera/video stream and show an OpenCV transformation."
    )
    parser.add_argument(
        "--source",
        default="0",
        help="Camera index or path to a video file (default: 0).",
    )
    parser.add_argument(
        "--transform",
        choices=("grayscale", "blur", "edges"),
        default="blur",
        help="Transformation: grayscale, blur, or edges (default: blur).",
    )
    args = parser.parse_args()
    capture = cv2.VideoCapture(parse_source(args.source))
    if not capture.isOpened():
        print(f"Error: could not open video source {args.source!r}")
        return 1
    cpu_count = max(1, os.cpu_count() or 1)
    interval_start = time.perf_counter()
    interval_cpu_start = time.process_time()
    frame_count = 0
    fps = 0.0
    cpu_percent = 0.0
    try:
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            processed = transform_frame(frame, args.transform)
            frame_count += 1
            elapsed = time.perf_counter() - interval_start
            if elapsed >= 1.0:
                fps = frame_count / elapsed
                cpu_elapsed = time.process_time() - interval_cpu_start
                cpu_percent = cpu_elapsed / elapsed / cpu_count * 100.0
                frame_count = 0
                interval_start = time.perf_counter()
                interval_cpu_start = time.process_time()
            status = (
                f"FPS: {fps:.1f} | CPU: {cpu_percent:.1f}% "
                f"| {args.transform}"
            )
            cv2.putText(
                processed,
                status,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
                cv2.LINE_AA,
            )
            cv2.imshow("OpenCV Lab 5", np.hstack((frame, processed)))
            key = cv2.waitKey(1) & 0xFF
            if key in (27, ord("q")):
                break
    finally:
        capture.release()
        cv2.destroyAllWindows()
    return 0
if __name__ == "__main__":
    raise SystemExit(main())