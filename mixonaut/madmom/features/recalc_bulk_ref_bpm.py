"""
2026-06-17.

modules de recalcul beat intensity bulk.
"""

from mixonaut.db.analyse.madmom_queries import get_all_bpm_contexts
from mixonaut.process_analyse.transposition.transposition import choose_reference_bpm
from mixonaut.utils.logger import LoggerProtocol, ensure_logger
from mixonaut.db.access import execute_many


def recalc_bulk_reference_bpm(
    logger: LoggerProtocol | None = None,
) -> None:
    """
    Recalcule le BPM métier pour tous les morceaux.

    Le BPM de référence est déterminé par choose_reference_bpm() à partir des données Madmom, avec Essentia comme
    fallback.

    Si aucun BPM exploitable n'est disponible, items.bpm est mis à NULL.
    """
    logger = ensure_logger(logger, __name__)

    batch_size = 5000
    rows = get_all_bpm_contexts(logger=logger)

    logger.info("Nb de morceaux à recalculer: %d", len(rows))

    updates: list[tuple[float | None, int]] = []
    valid_count = 0
    null_count = 0

    for index, row in enumerate(rows, start=1):
        bpm = choose_reference_bpm(
            bpm_main=row["bpm_main"],
            bpm_alt_1=row["bpm_alt_1"],
            bpm_alt_2=row["bpm_alt_2"],
            bpm_confidence=row["bpm_main_confidence"],
            fallback_bpm=row["essentia_bpm"],
        )

        bpm_value: float | None

        if bpm is None or bpm <= 0:
            bpm_value = None
            null_count += 1

            logger.debug(
                "Track ID %d: aucun BPM de référence exploitable -> NULL",
                row["id"],
            )
        else:
            bpm_value = float(bpm)
            valid_count += 1

            logger.debug(
                "Track ID %d: BPM de référence = %.2f",
                row["id"],
                bpm_value,
            )

        updates.append(
            (
                bpm_value,
                int(row["id"]),
            )
        )

        if len(updates) >= batch_size:
            execute_many(
                """
                UPDATE items
                SET bpm = ?
                WHERE id = ?
                """,
                updates,
            )

            logger.info(
                "Batch commit: %d/%d tracks parcourus",
                index,
                len(rows),
            )

            updates.clear()

    # Dernier batch
    if updates:
        execute_many(
            """
            UPDATE items
            SET bpm = ?
            WHERE id = ?
            """,
            updates,
        )

    logger.info(
        "Recalcul BPM terminé: %d tracks, %d BPM valides, %d NULL",
        len(rows),
        valid_count,
        null_count,
    )
