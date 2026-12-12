from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from pathlib import Path

from mixonaut.process_matching.models.models import (
    EnrichedTrackMatch,  # adapte l'import
)
from mixonaut.utils.logger import LoggerProtocol, ensure_logger
import re


def sanitize_filename_part(value: str) -> str:
    """
    Sanitize a string for safe use as part of a filename.
    """
    sanitized = value.strip()

    sanitized = re.sub(
        r'[<>:"/\\|?*]',
        "-",
        sanitized,
    )
    sanitized = re.sub(r"\s+", "-", sanitized)
    sanitized = re.sub(r"-{2,}", "-", sanitized)

    return sanitized.strip(" .-_")


def build_playlist_filename(
    *,
    track_id: int,
    title: str | None,
    target_bpm: float | None,
    genre: str | None,
) -> str:
    """
    Build a human-readable playlist filename.

    Examples:
        260918_128bpm_house_Baby-Be-Mine.m3u
        260918_128bpm_Baby-Be-Mine.m3u
        260918_house_Baby-Be-Mine.m3u
        260918_128bpm_house_track-26815.m3u
    """
    parts = [datetime.now().strftime("%y%m%d_%H%M%S")]

    if target_bpm is not None:
        parts.append(f"{round(target_bpm):.0f}bpm")

    if genre:
        sanitized_genre = sanitize_filename_part(genre)
        if sanitized_genre:
            parts.append(sanitized_genre)

    if title:
        sanitized_title = sanitize_filename_part(title)
        parts.append(sanitized_title if sanitized_title else f"track-{track_id}")
    else:
        parts.append(f"track-{track_id}")

    return "_".join(parts) + ".m3u"


def generate_m3u_from_matches(
    matches: Iterable[EnrichedTrackMatch],
    playlist_path: Path,
    *,
    include_extinf: bool = True,
    sort_by_score: bool = True,
    logger: LoggerProtocol | None = None,
) -> Path:
    logger = ensure_logger(logger, __name__)
    logger.info("Generating M3U playlist: %s", playlist_path)

    tracks = list(matches)  # 🔒 éviter les itérateurs consommés
    logger.debug("Number of tracks to write: %d", len(tracks))

    try:
        # logger.info("PLAYLIST STEP 1 | before mkdir")
        playlist_path.parent.mkdir(parents=True, exist_ok=True)
        # logger.info("PLAYLIST STEP 2 | after mkdir")

        if sort_by_score:
            tracks.sort(key=lambda m: m.get("score", 0.0), reverse=True)

        written = 0
        # logger.info("PLAYLIST STEP 3 | before open")
        with playlist_path.open("w", encoding="utf-8") as f:
            # logger.info("PLAYLIST STEP 4 | file opened")
            f.write("#EXTM3U\n")
            # logger.info("PLAYLIST STEP 5 | header written")
            for match in tracks:
                raw_path = match.get("path")

                if not raw_path:
                    logger.warning(
                        "Skipping track without path (id=%s)",
                        match.get("id"),
                    )
                    continue

                # normalisation path
                path_str = str(raw_path).strip()
                if not path_str or path_str == "Unknown":
                    logger.warning(
                        "Skipping track with invalid path (id=%s)",
                        match.get("id"),
                    )
                    continue

                artist = match.get("artist", "Unknown Artist")
                title = match.get("title", "Unknown Title")

                # 🔥 FIX ICI
                duration = match.get("features", {}).get("duration", -1)
                try:
                    duration_int = int(float(duration))
                except (TypeError, ValueError):
                    duration_int = -1

                if include_extinf:
                    f.write(f"#EXTINF:{duration_int},{artist} - {title}\n")

                f.write(f"{path_str}\n")
                written += 1

        logger.info(
            "Playlist generated: %s (%d tracks written)",
            playlist_path,
            written,
        )
        logger.info(
            "PLAYLIST FINAL CHECK | exists=%s | size=%d",
            playlist_path.exists(),
            playlist_path.stat().st_size if playlist_path.exists() else -1,
        )

        return playlist_path

    except Exception as exc:  # ⚠️ catch large pour debug
        logger.exception("Failed to generate M3U playlist")
        raise RuntimeError("Playlist generation failed") from exc
