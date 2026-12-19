"""Loads the exported artifacts and makes hybrid recommendations."""
import pickle
from pathlib import Path

import pandas as pd


class MovieNotFoundError(Exception):
    pass


def _min_max(series: pd.Series) -> pd.Series:
    """Scale to 0-1; returns 0.5 everywhere when all values are equal (no division by zero)."""
    span = series.max() - series.min()
    if span == 0:
        return pd.Series(0.5, index=series.index)
    return (series - series.min()) / span


class Recommender:
    """Content-based recommender with quality-aware hybrid re-ranking.

    Uses two files exported by the notebook:
      - movies.pkl:    movie_id, title, display_title, popularity, vote_average
      - neighbors.pkl: {'idx': top-k neighbour positions, 'score': cosine similarities}
    """

    def __init__(self, artifacts_dir: Path):
        with open(artifacts_dir / "movies.pkl", "rb") as f:
            self.movies: pd.DataFrame = pickle.load(f).reset_index(drop=True)
        with open(artifacts_dir / "neighbors.pkl", "rb") as f:
            neighbors = pickle.load(f)
        self.neighbor_idx = neighbors["idx"]
        self.neighbor_score = neighbors["score"]
        # case-insensitive title lookup -> row position
        self._lookup = {t.lower(): i for i, t in enumerate(self.movies["display_title"])}

    @property
    def titles(self) -> list[str]:
        return self.movies["display_title"].tolist()

    def search(self, query: str, limit: int = 10) -> list[str]:
        q = query.strip().lower()
        if not q:
            return []
        hits = self.movies[self.movies["display_title"].str.lower().str.contains(q, regex=False)]
        # titles that start with the query first, then the most popular
        hits = hits.assign(starts=hits["display_title"].str.lower().str.startswith(q))
        hits = hits.sort_values(["starts", "popularity"], ascending=[False, False])
        return hits["display_title"].head(limit).tolist()

    def recommend(self, title: str, n: int = 10) -> tuple[dict, list[dict]]:
        idx = self._lookup.get(title.strip().lower())
        if idx is None:
            raise MovieNotFoundError(f"Movie '{title}' was not found.")

        cand = self.movies.loc[self.neighbor_idx[idx]].copy()
        cand["similarity"] = self.neighbor_score[idx].astype(float)
        cand["quality"] = 0.6 * _min_max(cand["popularity"]) + 0.4 * _min_max(cand["vote_average"])
        cand["score"] = 0.7 * cand["similarity"] + 0.3 * cand["quality"]
        top = cand.sort_values("score", ascending=False).head(n)

        selected = self.movies.loc[idx]
        query = {"movie_id": int(selected["movie_id"]), "title": selected["display_title"]}
        results = [
            {
                "movie_id": int(r.movie_id),
                "title": r.display_title,
                "similarity": round(float(r.similarity), 4),
                "vote_average": float(r.vote_average),
                "popularity": round(float(r.popularity), 2),
                "score": round(float(r.score), 4),
            }
            for r in top.itertuples()
        ]
        return query, results
