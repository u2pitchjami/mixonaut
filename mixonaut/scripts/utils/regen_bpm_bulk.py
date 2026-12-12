"""2025-08-20 - scripts qui regen les features essentia."""

from mixonaut.utils.logger import get_logger
from mixonaut.utils.safe_runner import safe_main
from mixonaut.madmom.features.recalc_bulk_ref_bpm import recalc_bulk_reference_bpm

logger = get_logger("Beat Reference BPM Recalc Bulk")


@safe_main
def main() -> None:
    """


    Returns:
        None
    """

    logger.info("🔍 Démarrage du process Beat Reference BPM Recalc Bulk")

    try:
        recalc_bulk_reference_bpm(
            logger=logger,
        )
    except Exception:
        logger.exception("Erreur lors du recalcul")

    logger.info("🏁 Traitement Beat Reference BPM Recalc terminé")


if __name__ == "__main__":
    main()
