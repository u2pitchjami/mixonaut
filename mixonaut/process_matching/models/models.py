from typing import TypeAlias, TypedDict, Union
from mixonaut.process_matching.process.genre_vector import GenreVector
from typing import Literal


class TrackFeatures(TypedDict):
    bpm: float
    key: str
    beat_intensity: float
    mood_emb1: float
    mood_emb2: float
    duration: float
    rhythm_stability: float | None
    rhythm_intensity: float | None
    # Ancien système, gardé temporairement
    genre_emb1: float
    genre_emb2: float

    # Nouveau système
    genre_vector: GenreVector


class CandidateTrack(TrackFeatures):
    id: int


class MatchScores(TypedDict):
    key: float
    bpm: float
    genre: float
    duration: float
    beat: float
    mood: float


class TrackMatch(TypedDict):
    id: int
    score: float
    key: str
    reason: str
    scores: MatchScores
    features: CandidateTrack


# Champs métadonnées optionnels (total=False) ajoutés à TrackMatch
class EnrichedTrackMatch(TrackMatch, total=False):
    artist: str
    album: str
    title: str
    path: str


class BestCandidate(TypedDict):
    score: float
    key: str | None
    semitone: int
    transposed_bpm: float | None
    pitch_shift: float


TranspositionDict = dict[str, str | float]
TrackMatchList = list[TrackMatch]


GroupedTrackMatches = dict[str, TrackMatchList]
MatchResult = Union[TrackMatchList, GroupedTrackMatches]
TranspoCombo: TypeAlias = BestCandidate

EnrichedTrackMatchList = list[EnrichedTrackMatch]
GroupedEnrichedMatches = dict[str, EnrichedTrackMatchList]
MatchExportInput = EnrichedTrackMatchList | GroupedEnrichedMatches

type ScoreKey = Literal[
    "bpm",
    "key",
    "beat",
    "mood",
    "genre",
    "duration",
]

type RawScoreWeights = dict[ScoreKey, int]
type ScoreWeights = dict[ScoreKey, float]
