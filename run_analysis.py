from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

from src.analyzer import AnalysisOptions, analyze_video, build_summary, save_analysis


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analyze cafeteria crowd levels from a saved video.")
    parser.add_argument("--video", required=True, help="Path to the input mp4 video.")
    parser.add_argument("--date", required=True, help="Capture start datetime. Example: 2026-06-05 12:00:00")
    parser.add_argument("--interval", type=int, default=10, help="Sampling interval in seconds.")
    parser.add_argument("--model", default="yolov8n.pt", help="Ultralytics YOLO model name or local path.")
    parser.add_argument("--lat", type=float, help="School latitude for historical weather lookup.")
    parser.add_argument("--lon", type=float, help="School longitude for historical weather lookup.")
    parser.add_argument("--source-name", help="Optional label stored in the CSV.")
    parser.add_argument("--output", help="CSV output path.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    options = AnalysisOptions(
        video_path=Path(args.video),
        capture_date=datetime.strptime(args.date, "%Y-%m-%d %H:%M:%S"),
        interval_seconds=args.interval,
        model_name=args.model,
        latitude=args.lat,
        longitude=args.lon,
        source_name=args.source_name,
    )
    df = analyze_video(options)
    output_path = save_analysis(df, Path(args.output) if args.output else None)
    summary = build_summary(df)

    print(f"Saved CSV: {output_path}")
    for key, value in summary.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
