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


def test_verse_nav_accepts_empty_pointer_at_bible_boundary(make_client) -> None:
    # At the first and last verse the API sends `next: {}` / `previous: {}`
    # rather than omitting the key. A required `id` made this raise.
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": {
                    "id": "REV.22.21",
                    "bibleId": "bba9f40183526463-01",
                    "bookId": "REV",
                    "chapterId": "REV.22",
                    "next": {},
                    "previous": {"id": "REV.22.20", "number": "20"},
                }
            },
        )

    with make_client(handler) as client:
        verse = client.verses.get("bba9f40183526463-01", "REV.22.21")

    assert verse.next is not None
    assert verse.next.id is None
    assert verse.previous is not None
    assert verse.previous.id == "REV.22.20"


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


# API-2029. A missing flag means unknown, so it must stay ``None`` rather than
# become ``False``, and ``features`` itself can be ``{}`` or absent.
_TEXT_FEATURES = {
    "footnotes": True,
    "crossReferences": False,
    "sectionHeadings": True,
    "poetry": True,
    "wordsOfJesus": True,
    "divineName": "smallCaps",
    "introductions": True,
    "verseRanges": False,
    "verseSegments": False,
    "mappedVerses": True,
}


def _bible(**extra: object) -> dict[str, object]:
    return {"id": "b1", "name": "Test", **extra}


def test_bible_features_full_empty_absent_and_unknown(make_client) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "data": [
                    _bible(features=_TEXT_FEATURES),
                    _bible(features={}),
                    _bible(),
                    _bible(features={"divineName": "outlined", "studyNotes": True}),
                ]
            },
        )

    with make_client(handler) as client:
        full, empty, absent, unknown = client.bibles.list()

    assert full.features is not None
    assert full.features.cross_references is False
    assert full.features.divine_name == "smallCaps"
    assert full.features.mapped_verses is True
    assert empty.features is not None
    assert empty.features.footnotes is None
    assert absent.features is None
    assert unknown.features is not None
    assert unknown.features.divine_name == "outlined"
    assert unknown.features.model_extra == {"studyNotes": True}


def test_audio_bible_features_on_list_and_get(make_client) -> None:
    features = {"timecodes": True, "sections": False, "recordingStyle": "drama"}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/audio-bibles"):
            return httpx.Response(
                200, json={"data": [_bible(features=features), _bible(features={}), _bible()]}
            )
        return httpx.Response(
            200, json={"data": _bible(features=features, copyright="Public Domain", info=None)}
        )

    with make_client(handler) as client:
        full, empty, absent = client.audio_bibles.list()
        single = client.audio_bibles.get("b1")

    assert full.features is not None
    assert full.features.timecodes is True
    assert full.features.recording_style == "drama"
    assert empty.features is not None
    assert empty.features.sections is None
    assert absent.features is None
    assert single.features is not None
    assert single.features.sections is False
    assert single.copyright == "Public Domain"


@pytest.mark.parametrize(
    ("call", "expected"),
    [
        (lambda c: c.bibles.list(features=["footnotes", "wordsOfJesus"]), "footnotes,wordsOfJesus"),
        (lambda c: c.audio_bibles.list(features=["timecodes", "sections"]), "timecodes,sections"),
        (lambda c: c.bibles.list(features=[]), None),
    ],
    ids=["bibles", "audio-bibles", "empty-filter"],
)
def test_features_filter_is_sent_comma_separated(
    make_client, call: Callable[[BibleClient], object], expected: str | None
) -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={"data": []})

    with make_client(handler) as client:
        call(client)

    assert seen[0].url.params.get("features") == expected


# API-2164: fields the API reference documents that the models left to
# ``model_extra``.
def test_content_fields_from_the_api_reference(make_client) -> None:
    payloads: dict[str, object] = {
        "/v1/bibles/b1/books/GEN/chapters": [
            {
                "id": "GEN.1",
                "bibleId": "b1",
                "bookId": "GEN",
                "number": "1",
                "reference": "Genesis 1",
            }
        ],
        "/v1/bibles/b1/sections/GEN.S1": {
            "id": "GEN.S1",
            "bibleId": "b1",
            "bookId": "GEN",
            "chapterId": "GEN.1",
            "next": {"id": "GEN.S2", "title": "The Seventh Day"},
        },
        "/v1/bibles/b1": _bible(
            nameLocal="Prueba",
            relatedDbl=None,
            audioBibles=[{"id": "a1", "name": "Audio", "dblId": "d1"}],
        ),
        "/v1/audio-bibles/a1/books/GEN": {
            "id": "GEN",
            "bibleId": "a1",
            "chapters": [
                {"id": "GEN.1", "bibleId": "a1", "bookId": "GEN", "number": "1", "position": 1}
            ],
        },
        "/v1/audio-bibles/a1/chapters/LUK.7": {
            "id": "LUK.7",
            "bibleId": "a1",
            "bookId": "LUK",
            "number": "7",
            "reference": "Luke 7",
            "resourceUrl": "https://invalid.example.com/LUK.S40.mp3",
            "expiresAt": "1796110071",
            "copyright": "Public Domain",
            "section": {"id": "LUK.S40", "firstVerseId": "LUK.7.36", "lastVerseId": "LUK.8.3"},
            "next": {"id": "LUK.8", "number": 8, "bookId": "LUK"},
        },
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"data": payloads[request.url.path]})

    with make_client(handler) as client:
        chapters = client.chapters.list("b1", "GEN")
        section = client.sections.get("b1", "GEN.S1")
        bible = client.bibles.get("b1")
        book = client.audio_bibles.get_book("a1", "GEN", include_chapters=True)
        chapter = client.audio_bibles.get_chapter("a1", "LUK.7")

    assert chapters[0].reference == "Genesis 1"
    assert section.chapter_id == "GEN.1"
    assert section.next is not None
    assert section.next.title == "The Seventh Day"
    assert bible.name_local == "Prueba"
    assert bible.audio_bibles[0].dbl_id == "d1"
    assert book.chapters is not None
    assert book.chapters[0].position == 1
    assert chapter.reference == "Luke 7"
    assert chapter.expires_at == 1796110071
    assert chapter.copyright == "Public Domain"
    assert chapter.section is not None
    assert chapter.section.last_verse_id == "LUK.8.3"
    assert chapter.next is not None
    assert chapter.next.number == "8"
