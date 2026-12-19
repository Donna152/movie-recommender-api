"""FastAPI app: a JSON API plus a simple web page for the movie recommender."""
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import config
from app.recommender import MovieNotFoundError, Recommender
from app.schemas import Health, Movie, Recommendation, RecommendResponse, SearchResponse
from app.tmdb import fetch_posters

templates = Jinja2Templates(directory=str(config.BASE_DIR / "app" / "templates"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    # load the artifacts once at start-up, not on every request
    app.state.recommender = Recommender(config.ARTIFACTS_DIR)
    yield


app = FastAPI(
    title="Movie Recommender API",
    description="Content-based movie recommendations (TF-IDF + cosine similarity) with hybrid re-ranking.",
    version="1.0.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=str(config.BASE_DIR / "app" / "static")), name="static")


def get_recommender(request: Request) -> Recommender:
    return request.app.state.recommender


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.get("/health", response_model=Health)
def health(request: Request):
    return Health(status="ok", movies_loaded=len(get_recommender(request).movies))


@app.get("/api/movies/search", response_model=SearchResponse)
def search(request: Request, q: str = Query(..., min_length=1, max_length=100), limit: int = Query(10, ge=1, le=50)):
    return SearchResponse(results=get_recommender(request).search(q, limit))


@app.get("/api/recommend", response_model=RecommendResponse)
async def recommend(
    request: Request,
    title: str = Query(..., min_length=1, max_length=200, description="Movie title, e.g. Avatar"),
    n: int = Query(config.DEFAULT_TOP_N, ge=1, le=config.MAX_TOP_N),
):
    try:
        query, results = get_recommender(request).recommend(title, n)
    except MovieNotFoundError as err:
        raise HTTPException(status_code=404, detail=str(err))

    posters = await fetch_posters([query["movie_id"]] + [r["movie_id"] for r in results])
    return RecommendResponse(
        query=Movie(**query, poster_url=posters[0]),
        recommendations=[Recommendation(**r, poster_url=p) for r, p in zip(results, posters[1:])],
    )
