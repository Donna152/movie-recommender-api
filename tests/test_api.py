def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "movies_loaded": 5}


def test_home_page(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Movie Recommender" in r.text


def test_recommend_returns_ranked_results(client):
    r = client.get("/api/recommend", params={"title": "Avatar (2009)", "n": 3})
    assert r.status_code == 200
    data = r.json()
    assert data["query"]["title"] == "Avatar (2009)"
    recs = data["recommendations"]
    assert len(recs) == 3
    assert all(m["movie_id"] != 1 for m in recs)            # never recommends itself
    scores = [m["score"] for m in recs]
    assert scores == sorted(scores, reverse=True)            # sorted by hybrid score


def test_recommend_is_case_insensitive(client):
    r = client.get("/api/recommend", params={"title": "  aliens "})
    assert r.status_code == 200


def test_unknown_movie_returns_404(client):
    r = client.get("/api/recommend", params={"title": "Not A Real Movie"})
    assert r.status_code == 404


def test_invalid_n_returns_422(client):
    r = client.get("/api/recommend", params={"title": "Up", "n": 0})
    assert r.status_code == 422


def test_search(client):
    r = client.get("/api/movies/search", params={"q": "ava"})
    assert r.status_code == 200
    assert r.json()["results"][0].startswith("Avatar")
