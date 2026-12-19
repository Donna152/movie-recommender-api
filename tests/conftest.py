"""Builds a tiny set of artifacts so the tests run without the real dataset."""
import pickle

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient


@pytest.fixture(scope="session")
def client(tmp_path_factory, monkeypatch_session):
    art = tmp_path_factory.mktemp("artifacts")
    movies = pd.DataFrame({
        "movie_id": [1, 2, 3, 4, 5],
        "title": ["Avatar", "Aliens", "Up", "Cars", "Avatar"],
        "display_title": ["Avatar (2009)", "Aliens", "Up", "Cars", "Avatar (2022)"],
        "popularity": [150.0, 60.0, 90.0, 40.0, 120.0],
        "vote_average": [7.2, 7.9, 7.8, 6.7, 7.6],
    })
    idx = np.array([[1, 4, 2, 3], [0, 4, 3, 2], [3, 0, 1, 4], [2, 1, 0, 4], [0, 1, 2, 3]], dtype=np.int32)
    score = np.array([[.9, .8, .2, .1], [.9, .7, .3, .2], [.8, .3, .2, .1], [.8, .4, .2, .1], [.9, .6, .3, .2]], dtype=np.float32)
    with open(art / "movies.pkl", "wb") as f:
        pickle.dump(movies, f)
    with open(art / "neighbors.pkl", "wb") as f:
        pickle.dump({"idx": idx, "score": score}, f)

    from app import config
    monkeypatch_session.setattr(config, "ARTIFACTS_DIR", art)
    monkeypatch_session.setattr(config, "TMDB_API_KEY", "")  # no network calls in tests
    from app.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def monkeypatch_session():
    mp = pytest.MonkeyPatch()
    yield mp
    mp.undo()
