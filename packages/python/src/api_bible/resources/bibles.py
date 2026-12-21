from __future__ import annotations

from collections.abc import Mapping

from .._serialize import to_query
from ..models import ApiResponse, Bible, TextBibleFeatureFlag
from ._base import BaseResource, _AsyncBaseResource


class BiblesResource(BaseResource):
    """Endpoints under ``/bibles``."""

    def list(
        self,
        *,
        language: str | None = None,
        abbreviation: str | None = None,
        name: str | None = None,
        ids: list[str] | None = None,
        include_full_details: bool | None = None,
        features: list[TextBibleFeatureFlag] | None = None,
        timeout: float | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> list[Bible]:
        """Return the bibles matching the given filters.

        ``features`` keeps only bibles that have every listed feature.
        """
        params = to_query(
            language=language,
            abbreviation=abbreviation,
            name=name,
            ids=ids,
            include_full_details=include_full_details,
            features=features or None,
        )
        resp = self._transport.request(
            "GET",
            "/bibles",
            model=ApiResponse[list[Bible]],
            params=params or None,
            timeout=timeout,
            extra_headers=headers,
        )
        return resp.data

    def get(
        self,
        bible_id: str,
        *,
        timeout: float | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> Bible:
        """Return a single bible by id."""
        resp = self._transport.request(
            "GET",
            "/bibles/{bible_id}",
            model=ApiResponse[Bible],
            path_params={"bible_id": bible_id},
            timeout=timeout,
            extra_headers=headers,
        )
        return resp.data


class AsyncBiblesResource(_AsyncBaseResource):
    """Async :class:`BiblesResource`. Endpoints under ``/bibles``."""

    async def list(
        self,
        *,
        language: str | None = None,
        abbreviation: str | None = None,
        name: str | None = None,
        ids: list[str] | None = None,
        include_full_details: bool | None = None,
        features: list[TextBibleFeatureFlag] | None = None,
        timeout: float | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> list[Bible]:
        """Return the bibles matching the given filters.

        ``features`` keeps only bibles that have every listed feature.
        """
        params = to_query(
            language=language,
            abbreviation=abbreviation,
            name=name,
            ids=ids,
            include_full_details=include_full_details,
            features=features or None,
        )
        resp = await self._transport.request(
            "GET",
            "/bibles",
            model=ApiResponse[list[Bible]],
            params=params or None,
            timeout=timeout,
            extra_headers=headers,
        )
        return resp.data

    async def get(
        self,
        bible_id: str,
        *,
        timeout: float | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> Bible:
        """Return a single bible by id."""
        resp = await self._transport.request(
            "GET",
            "/bibles/{bible_id}",
            model=ApiResponse[Bible],
            path_params={"bible_id": bible_id},
            timeout=timeout,
            extra_headers=headers,
        )
        return resp.data
