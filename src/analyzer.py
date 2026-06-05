from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterator, Optional

import cv2
import pandas as pd
from ultralytics import YOLO

from src.config import DEFAULT_INTERVAL_SECONDS, DEFAULT_MODEL_NAME, OUTPUT_DIR, PERSON_CLASS_ID
from src.weather import WeatherInfo, fetch_weather_by_datetime

WEEKDAY_CODES = {
    0: "Mon",
    1: "Tue",
    2: "Wed",
    3: "Thu",
    4: "Fri",
    5: "Sat",
    6: "Sun",
}


@dataclass
class AnalysisOptions:
    video_path: Path
    capture_date: datetime
    interval_seconds: int = DEFAULT_INTERVAL_SECONDS
    model_name: str = DEFAULT_MODEL_NAME
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    source_name: Optional[str] = None


def stream_video_analysis(options: AnalysisOptions) -> Iterator[dict]:
    model = YOLO(options.model_name)
    capture = cv2.VideoCapture(str(options.video_path))
    weather_cache: dict[datetime, WeatherInfo] = {}

    if not capture.isOpened():
        raise ValueError(f"Could not open video: {options.video_path}")

    fps = capture.get(cv2.CAP_PROP_FPS) or 0
    if fps <= 0:
        capture.release()
        raise ValueError("Video FPS could not be determined.")

    total_frames = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_step = max(int(fps * options.interval_seconds), 1)

    frame_index = 0
    while frame_index < total_frames:
        capture.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ok, frame = capture.read()
        if not ok:
            break

        result = model.predict(frame, verbose=False, classes=[PERSON_CLASS_ID])[0]
        count = len(result.boxes)
        observed_at = options.capture_date + timedelta(seconds=frame_index / fps)
        weather = None
        if options.latitude is not None and options.longitude is not None:
            weather_key = observed_at.replace(minute=0, second=0, microsecond=0)
            if weather_key not in weather_cache:
                weather_cache[weather_key] = fetch_weather_by_datetime(observed_at, options.latitude, options.longitude)
            weather = weather_cache[weather_key]
        annotated_frame = result.plot()

        row = {
            "source": options.source_name or options.video_path.name,
            "date": observed_at.date().isoformat(),
            "weekday": WEEKDAY_CODES[observed_at.weekday()],
            "time": observed_at.strftime("%H:%M:%S"),
            "count": int(count),
            "temperature_c": getattr(weather, "temperature_c", None),
            "precipitation_mm": getattr(weather, "precipitation_mm", None),
            "weather": getattr(weather, "weather", None),
        }
        progress = min((frame_index + frame_step) / max(total_frames, 1), 1.0)

        yield {
            "row": row,
            "frame": annotated_frame,
            "progress": progress,
            "observed_at": observed_at,
            "count": int(count),
        }
        frame_index += frame_step

    capture.release()


def analyze_video(options: AnalysisOptions) -> pd.DataFrame:
    rows = [item["row"] for item in stream_video_analysis(options)]
    if not rows:
        raise ValueError("No frames were analyzed from the video.")

    return pd.DataFrame(rows)


def save_analysis(df: pd.DataFrame, output_path: Optional[Path] = None) -> Path:
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = OUTPUT_DIR / f"cafeteria_analysis_{timestamp}.csv"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")
    return output_path


def build_summary(df: pd.DataFrame) -> dict:
    peak_row = df.loc[df["count"].idxmax()]
    return {
        "records": int(len(df)),
        "average_count": round(float(df["count"].mean()), 2),
        "max_count": int(peak_row["count"]),
        "peak_time": f'{peak_row["date"]} {peak_row["time"]}',
    }
