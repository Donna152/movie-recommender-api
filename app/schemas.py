"""Typed API responses (also documented automatically in /docs)."""
from pydantic import BaseModel


class Movie(BaseModel):
    movie_id: int
    title: str
    poster_url: str | None = None


class Recommendation(Movie):
    similarity: float
    vote_average: float
    popularity: float
    score: float


class RecommendResponse(BaseModel):
    query: Movie
    recommendations: list[Recommendation]


class SearchResponse(BaseModel):
    results: list[str]


class Health(BaseModel):
    status: str
    movies_loaded: int
