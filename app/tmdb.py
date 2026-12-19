"""Fetches poster URLs from the TMDB API (cached, with a timeout and a safe fallback)."""
import asyncio
import logging
import httpx

from app import config

log = logging.getLogger(__name__)


_cache: dict[int, str | None] = {}


async def fetch_poster(client: httpx.AsyncClient, movie_id: int) -> str | None:
    if movie_id in _cache:
        return _cache[movie_id]
    if not config.TMDB_API_KEY:
        return None
    try:
        resp = await client.get(
            f"https://api.themoviedb.org/3/movie/{movie_id}",
            params={"api_key": config.TMDB_API_KEY},
            timeout=config.TMDB_TIMEOUT,
        )
        resp.raise_for_status()
        path = resp.json().get("poster_path")
        url = f"{config.POSTER_BASE_URL}{path}" if path else None
    except (httpx.HTTPError, ValueError) as err:
        log.warning("Poster fetch failed for %s: %s", movie_id, err)
        return None  # don't cache failures, so a later request can retry
    if len(_cache) < 5000:
        _cache[movie_id] = url
    return url


async def fetch_posters(movie_ids: list[int]) -> list[str | None]:
    """Fetch all posters in parallel, so 10 posters take about as long as one."""
    async with httpx.AsyncClient() as client:
        return await asyncio.gather(*(fetch_poster(client, m) for m in movie_ids))
