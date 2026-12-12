"""
2020-08-20 module de paramétrage pour le matching.
"""

from __future__ import annotations
from mixonaut.process_matching.models.models import ScoreWeights, RawScoreWeights

WEIGHT_PROFILES: dict[str, RawScoreWeights] = {
    "standard": {
        "key": 5,
        "genre": 50,
        "beat": 20,
        "bpm": 10,
        "mood": 10,
        "duration": 5,
    },
    "sim": {
        "key": 0,
        "genre": 50,
        "beat": 30,
        "bpm": 0,
        "mood": 20,
        "duration": 0,
    },
}


def get_weights(profile: str = "standard") -> ScoreWeights:
    """
    Poids par profil, clés alignées avec compute_candidate_scores:

    'bpm', 'key', 'beat', 'mood', 'genre', 'duration'.

    Retourne des floats normalisées (somme = 1.0).
    """
    raw = WEIGHT_PROFILES.get(
        profile,
        WEIGHT_PROFILES["standard"],
    )

    total = float(sum(raw.values())) or 1.0

    return {key: value / total for key, value in raw.items()}
