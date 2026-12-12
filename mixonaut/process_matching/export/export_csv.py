"""
Export des résultats du matching Mixonaut au format CSV.
"""

from __future__ import annotations

import csv
from datetime import datetime
from pathlib import Path

from mixonaut.process_matching.models.matching import MatchFilters
from mixonaut.process_matching.models.models import (
    EnrichedTrackMatch,
    MatchExportInput,
)
from mixonaut.utils.config import EXPORT_COMPATIBLE_TRACKS
from mixonaut.utils.logger import LoggerProtocol, ensure_logger


CSV_COLUMNS = (
    "transition_type",
    "artist",
    "title",
    "album",
    "bpm",
    "key",
    "beat_intensity",
    "rhythm_stability",
    "rhythm_intensity",
    "score",
    "key_score",
    "bpm_score",
    "genre_score",
    "duration_score",
    "beat_score",
    "mood_score",
)


def export_matches_to_csv(
    track_id: int,
    results: MatchExportInput,
    filters: MatchFilters,
    output_dir: str = EXPORT_COMPATIBLE_TRACKS,
    logger: LoggerProtocol | None = None,
) -> str:
    """
    Export matching results to a CSV file.
    """
    logger = ensure_logger(logger, __name__)

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    export_dir = Path(output_dir)
    export_dir.mkdir(parents=True, exist_ok=True)

    filename = f"mixonaut_matches_{track_id}_{timestamp}.csv"
    output_path = export_dir / filename

    try:
        with output_path.open(
            "w",
            encoding="utf-8",
            newline="",
        ) as file_handle:
            writer = csv.DictWriter(
                file_handle,
                fieldnames=CSV_COLUMNS,
            )
            writer.writeheader()

            if isinstance(results, dict):
                for transition_type, matches in results.items():
                    _write_csv_matches(
                        writer,
                        transition_type,
                        matches,
                    )
            elif isinstance(results, list):
                _write_csv_matches(
                    writer,
                    "All Compatible Tracks",
                    results,
                )
            else:
                raise TypeError(f"Unsupported CSV input type: {type(results).__name__}")

    except (OSError, csv.Error) as exc:
        logger.error(
            "CSV export failed for track id=%s: %s",
            track_id,
            exc,
        )
        raise

    logger.info("CSV export completed: %s", output_path)
    return str(output_path)


def _write_csv_matches(
    writer: csv.DictWriter[str],
    transition_type: str,
    matches: list[EnrichedTrackMatch],
) -> None:
    """
    Write enriched matching results to a CSV writer.
    """

    for match in matches:
        features = match["features"]
        scores = match["scores"]

        writer.writerow(
            {
                "transition_type": transition_type,
                "artist": match.get("artist", ""),
                "title": match.get("title", ""),
                "album": match.get("album", ""),
                "bpm": round(features["bpm"], 1),
                "key": features["key"],
                "beat_intensity": features["beat_intensity"],
                "rhythm_stability": features["rhythm_stability"],
                "rhythm_intensity": features["rhythm_intensity"],
                "score": round(match["score"], 3),
                "key_score": round(scores["key"], 3),
                "bpm_score": round(scores["bpm"], 3),
                "genre_score": round(scores["genre"], 3),
                "duration_score": round(scores["duration"], 3),
                "beat_score": round(scores["beat"], 3),
                "mood_score": round(scores["mood"], 3),
            }
        )
