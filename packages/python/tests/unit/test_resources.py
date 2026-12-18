from __future__ import annotations

from collections.abc import Callable

import httpx
import pytest

from api_bible import Bible, BibleClient, Chapter, InvalidInputError


def test_bibles_list_maps_aliases(make_client) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["language"] == "eng"
        return httpx.Response(
            200,
            json={
                "data": [
                    {
                        "id": "bba9f40183526463-01",
                        "name": "Berean Standard Bible",
                        "abbreviationLocal": "BSB",
                        "language": {"id": "eng", "name": "English", "nameLocal": "English"},
                    }
                ]
            },
        )

    with make_client(handler) as client:
        bibles = client.bibles.list(language="eng")

    assert len(bibles) == 1
    bible = bibles[0]
    assert isinstance(bible, Bible)
    assert bible.abbreviation_local == "BSB"  # camelCase alias -> snake_case attr
    assert bible.language is not None
    assert bible.language.name_local == "English"


def test_bibles_get_builds_path(make_client) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/bibles/abc"
        return httpx.Response(200, json={"data": {"id": "abc", "name": "Test"}})

    with make_client(handler) as client:
        bible = client.bibles.get("abc")

    assert bible.id == "abc"


def test_chapter_get_sends_content_params_and_parses_string_content(make_client) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["content-type"] == "text"
        assert request.url.params["include-notes"] == "false"
        return httpx.Response(
            200,
            json={
                "data": {
                    "id": "GEN.1",
                    "bibleId": "b1",
                    "bookId": "GEN",
                    "number": "1",
                    "content": "In the beginning...",
                }
            },
        )

    with make_client(handler) as client:
        chapter = client.chapters.get("b1", "GEN.1", content_type="text", include_notes=False)

    assert isinstance(chapter, Chapter)
    assert chapter.book_id == "GEN"
    assert chapter.content == "In the beginning..."


def test_chapter_get_with_meta_returns_data_and_meta(make_client) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.params["content-type"] == "text"
        return httpx.Response(
            200,
            json={
                "data": {
                    "id": "GEN.1",
                    "bibleId": "b1",
                    "bookId": "GEN",
                    "number": "1",
                    "content": "In the beginning...",
                },
                "meta": {"fumsId": "fums-1"},
            },
        )

    with make_client(handler) as client:
        result = client.chapters.get_with_meta("b1", "GEN.1", content_type="text")

    assert isinstance(result.data, Chapter)
    assert result.data.content == "In the beginning..."
    assert result.meta is not None
    assert result.meta.fums_id == "fums-1"


def test_get_with_meta_meta_is_none_when_response_omits_it(make_client) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"data": {"id": "GEN.1", "bibleId": "b1", "bookId": "GEN", "number": "1"}}
        )

    with make_client(handler) as client:
        result = client.chapters.get_with_meta("b1", "GEN.1")

    assert isinstance(result.data, Chapter)
    assert result.meta is None


def test_search_sends_query_and_parses_results(make_client) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/bibles/b1/search"
        assert request.url.params["query"] == "love"
        assert request.url.params["limit"] == "5"
        return httpx.Response(
            200,
            json={
                "data": {
                    "query": "love",
                    "total": 1,
                    "verseCount": 1,
                    "verses": [{"id": "JHN.3.16", "reference": "John 3:16", "text": "For God..."}],
                }
            },
        )

    with make_client(handler) as client:
        result = client.search.search("b1", "love", limit=5)

    assert result.total == 1
    assert result.verses[0].reference == "John 3:16"


# Regression coverage for the shapes that made the TypeScript SDK throw. The
# equivalent contract cases (`verses.get.boundary`, `search.reference`) exercise
# these against recorded live payloads; these keep them covered without a key.


@pytest.mark.parametrize(
    ("nav", "next_id", "previous_id"),
    [
        ({"next": {}, "previous": {"id": "GEN.1.1", "number": "1"}}, None, "GEN.1.1"),
        ({"next": {"id": "GEN.1.3", "number": "3"}, "previous": {}}, "GEN.1.3", None),
        ({"next": {"id": "GEN.1.3"}, "previous": {"id": "GEN.1.1"}}, "GEN.1.3", "GEN.1.1"),
        ({}, None, None),
    ],
    ids=["last-verse", "first-verse", "middle-verse", "keys-missing"],
)
def test_verse_nav_reads_empty_pointer_as_none(make_client, nav, next_id, previous_id) -> None:
    # At the first and last verse the API sends `previous: {}` / `next: {}`
    # rather than omitting the key. An empty model would be truthy.
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": {
                    "id": "GEN.1.2",
                    "bibleId": "bba9f40183526463-01",
                    "bookId": "GEN",
                    "chapterId": "GEN.1",
                    **nav,
                }
            },
        )

    with make_client(handler) as client:
        verse = client.verses.get("bba9f40183526463-01", "GEN.1.2")

    assert (verse.next.id if verse.next else None) == next_id
    assert (verse.previous.id if verse.previous else None) == previous_id
    if next_id is None:
        assert verse.next is None
    if previous_id is None:
        assert verse.previous is None


def test_reference_search_parses_without_paging_scalars(make_client) -> None:
    # A query the API reads as a scripture reference returns `passages` alone —
    # no query/limit/offset/total/verseCount, and no `verses` key.
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": {
                    "passages": [
                        {
                            "id": "JHN.3.16-JHN.3.19",
                            "orgId": "JHN.3.16-JHN.3.19",
                            "bibleId": "bba9f40183526463-01",
                            "bookId": "JHN",
                            "chapterIds": ["JHN.3"],
                            "reference": "John 3:16-19",
                            "content": "<p>For God so loved the world…</p>",
                            "verseCount": 4,
                            "copyright": "Berean Standard Bible",
                        }
                    ]
                }
            },
        )

    with make_client(handler) as client:
        result = client.search.search("bba9f40183526463-01", "John 3:16-19")

    assert result.total is None
    assert result.verses == []
    assert len(result.passages) == 1
    passage = result.passages[0]
    assert passage.reference == "John 3:16-19"
    assert passage.content is not None  # `content`, not `text`
    assert passage.verse_count == 4
    assert passage.copyright == "Berean Standard Bible"


def test_bible_exposes_copyright_and_info(make_client) -> None:
    # Terms §7 requires displaying both; previously they fell to `model_extra`.
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": {
                    "id": "abc",
                    "name": "Test",
                    "copyright": "Public Domain",
                    "info": None,
                }
            },
        )

    with make_client(handler) as client:
        bible = client.bibles.get("abc")

    assert bible.copyright == "Public Domain"
    assert bible.info is None


@pytest.mark.parametrize(
    "call",
    [
        lambda c: c.bibles.get(""),
        lambda c: c.bibles.get(".."),
        lambda c: c.chapters.get("..", ".."),
        lambda c: c.verses.get("b1", ""),
    ],
    ids=["bibles-empty", "bibles-dotdot", "chapters-dotdot", "verses-empty"],
)
def test_invalid_path_ids_raise_without_request(
    make_client, call: Callable[[BibleClient], object]
) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError(f"no request should be sent, got {request.url}")

    with make_client(handler) as client, pytest.raises(InvalidInputError):
        call(client)
