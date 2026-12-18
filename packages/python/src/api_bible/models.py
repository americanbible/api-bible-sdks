"""Pydantic v2 response models.

Grouped in one module by design (not one file per entity). Every model allows
unknown fields (``extra="allow"``) so additive API changes never break
consumers, and accepts both the API's camelCase keys and the snake_case
attribute names (``populate_by_name``).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator

__all__ = [
    "ApiResponse",
    "Result",
    "Meta",
    "Language",
    "Country",
    "ContentNode",
    "Bible",
    "Book",
    "ChapterSummary",
    "Chapter",
    "VerseSummary",
    "Verse",
    "Passage",
    "SectionSummary",
    "Section",
    "AudioBible",
    "AudioBibleSummary",
    "AudioBook",
    "AudioChapter",
    "Timecode",
    "SearchResult",
    "SearchVerse",
    "SearchPassage",
]

DataT = TypeVar("DataT")


class _Model(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)


# Polymorphic content: a string for `html`/`text` content types, or a list of
# nodes for the `json` content type.
class ContentNode(_Model):
    """A node of structured (`json` content-type) scripture content."""


ContentField = str | list[ContentNode]


class Meta(_Model):
    """FUMS (Fair Use Management System) analytics metadata.

    api.bible returns this alongside responses so usage can be reported back for
    fair-use tracking. Current responses populate ``fums_token`` (the value you
    submit when reporting usage); the remaining fields belong to the older
    JavaScript-embed flow and are frequently absent. Any field not listed here is
    still preserved, since the model allows unknown fields (``extra="allow"``).
    """

    fums_token: str | None = Field(default=None, alias="fumsToken")
    fums_id: str | None = Field(default=None, alias="fumsId")
    fums: str | None = None
    fums_js: str | None = Field(default=None, alias="fumsJs")
    fums_js_include: str | None = Field(default=None, alias="fumsJsInclude")
    fums_no_script: str | None = Field(default=None, alias="fumsNoScript")


class Language(_Model):
    id: str
    name: str
    name_local: str | None = Field(default=None, alias="nameLocal")
    script: str | None = None
    script_code: str | None = Field(default=None, alias="scriptCode")
    script_direction: str | None = Field(default=None, alias="scriptDirection")


class Country(_Model):
    id: str
    name: str
    name_local: str | None = Field(default=None, alias="nameLocal")


class _Nav(_Model):
    """A next/previous navigation pointer."""

    id: str
    number: str | None = None
    book_id: str | None = Field(default=None, alias="bookId")


class _Navigable(_Model):
    """Adds ``next`` / ``previous``, each ``None`` when there is nowhere to go.

    At the first and last verse of a Bible the API sends ``previous: {}`` /
    ``next: {}`` rather than omitting the key. A model instance is always truthy,
    so an empty pointer is read as ``None`` to keep ``if verse.next:`` honest.
    Chapters and sections omit the key at their boundaries.
    """

    next: _Nav | None = None
    previous: _Nav | None = None

    @field_validator("next", "previous", mode="before")
    @classmethod
    def _empty_nav_is_none(cls, value: object) -> object:
        return None if value == {} else value


class Bible(_Model):
    id: str
    name: str
    dbl_id: str | None = Field(default=None, alias="dblId")
    abbreviation: str | None = None
    abbreviation_local: str | None = Field(default=None, alias="abbreviationLocal")
    description: str | None = None
    description_local: str | None = Field(default=None, alias="descriptionLocal")
    language: Language | None = None
    countries: list[Country] = Field(default_factory=list)
    type: str | None = None
    updated_at: str | None = Field(default=None, alias="updatedAt")
    # API.Bible's Terms §7 require displaying both. Returned by `bibles.get` and
    # by `bibles.list(include_full_details=True)`; the plain listing omits them,
    # and `info` is null on some Bibles.
    copyright: str | None = None
    info: str | None = None


class Book(_Model):
    id: str
    bible_id: str = Field(alias="bibleId")
    abbreviation: str | None = None
    name: str | None = None
    name_long: str | None = Field(default=None, alias="nameLong")
    chapters: list[ChapterSummary] | None = None


class ChapterSummary(_Model):
    id: str
    bible_id: str = Field(alias="bibleId")
    book_id: str = Field(alias="bookId")
    number: str
    position: int | None = None


class Chapter(_Navigable, ChapterSummary):
    reference: str | None = None
    verse_count: int | None = Field(default=None, alias="verseCount")
    content: ContentField | None = None
    copyright: str | None = None


class VerseSummary(_Model):
    id: str
    org_id: str | None = Field(default=None, alias="orgId")
    bible_id: str = Field(alias="bibleId")
    book_id: str = Field(alias="bookId")
    chapter_id: str = Field(alias="chapterId")
    reference: str | None = None


class Verse(_Navigable, VerseSummary):
    content: ContentField | None = None
    verse_count: int | None = Field(default=None, alias="verseCount")
    copyright: str | None = None


class Passage(_Model):
    id: str
    bible_id: str = Field(alias="bibleId")
    org_id: str | None = Field(default=None, alias="orgId")
    book_id: str | None = Field(default=None, alias="bookId")
    chapter_ids: list[str] | None = Field(default=None, alias="chapterIds")
    reference: str | None = None
    content: ContentField | None = None
    verse_count: int | None = Field(default=None, alias="verseCount")
    copyright: str | None = None


class SectionSummary(_Model):
    id: str
    bible_id: str = Field(alias="bibleId")
    book_id: str = Field(alias="bookId")
    title: str | None = None
    first_verse_id: str | None = Field(default=None, alias="firstVerseId")
    last_verse_id: str | None = Field(default=None, alias="lastVerseId")
    first_verse_org_id: str | None = Field(default=None, alias="firstVerseOrgId")
    last_verse_org_id: str | None = Field(default=None, alias="lastVerseOrgId")


class Section(_Navigable, SectionSummary):
    content: ContentField | None = None
    verse_count: int | None = Field(default=None, alias="verseCount")
    copyright: str | None = None


class AudioBibleSummary(_Model):
    id: str
    name: str
    name_local: str | None = Field(default=None, alias="nameLocal")
    description: str | None = None
    abbreviation: str | None = None
    language: Language | None = None
    countries: list[Country] = Field(default_factory=list)


class AudioBible(AudioBibleSummary):
    dbl_id: str | None = Field(default=None, alias="dblId")
    relations: list[Bible] | None = None
    updated_at: str | None = Field(default=None, alias="updatedAt")


class AudioBook(_Model):
    id: str
    bible_id: str = Field(alias="bibleId")
    abbreviation: str | None = None
    name: str | None = None
    name_long: str | None = Field(default=None, alias="nameLong")
    audio: str | None = None


class Timecode(_Model):
    """One verse's position in a chapter's audio.

    ``start`` and ``end`` are seconds into the audio, sent as 3-decimal strings
    (e.g. ``"4.240"``). ``verse_id`` is usually one verse but can be a range
    when one recording covers several verses (e.g. ``"GEN.1.6-GEN.1.7"``), so a
    lookup by a single verse id can miss.
    """

    start: str
    end: str
    verse_id: str = Field(alias="verseId")


class AudioChapter(_Model):
    id: str
    bible_id: str = Field(alias="bibleId")
    book_id: str = Field(alias="bookId")
    number: str | None = None
    resource_url: str | None = Field(default=None, alias="resourceUrl")
    # Present only when requested with ``include_timecodes=True`` and api.bible
    # has timecode data for the chapter.
    timecodes: list[Timecode] | None = None


class SearchVerse(_Model):
    id: str
    org_id: str | None = Field(default=None, alias="orgId")
    bible_id: str | None = Field(default=None, alias="bibleId")
    book_id: str | None = Field(default=None, alias="bookId")
    chapter_id: str | None = Field(default=None, alias="chapterId")
    reference: str | None = None
    text: str | None = None


class SearchPassage(_Model):
    id: str
    bible_id: str | None = Field(default=None, alias="bibleId")
    org_id: str | None = Field(default=None, alias="orgId")
    book_id: str | None = Field(default=None, alias="bookId")
    chapter_ids: list[str] | None = Field(default=None, alias="chapterIds")
    reference: str | None = None
    # Always an HTML string: /search takes no content-type parameter, so the
    # node-array variant cannot occur here. A passage carries `content`; it is
    # `SearchVerse` that carries `text`.
    content: str | None = None
    verse_count: int | None = Field(default=None, alias="verseCount")
    copyright: str | None = None


class SearchResult(_Model):
    query: str | None = None
    limit: int | None = None
    offset: int | None = None
    total: int | None = None
    verse_count: int | None = Field(default=None, alias="verseCount")
    verses: list[SearchVerse] = Field(default_factory=list)
    passages: list[SearchPassage] = Field(default_factory=list)


class ApiResponse(_Model, Generic[DataT]):
    """The ``{ data, meta }`` envelope every endpoint returns."""

    data: DataT
    meta: Meta | None = None


@dataclass(frozen=True)
class Result(Generic[DataT]):
    """A response payload paired with its FUMS ``meta``.

    Returned by the ``*_with_meta`` resource methods for callers that need the
    per-response FUMS analytics metadata tied reliably to *this* response. Prefer
    it over :attr:`BibleClient.last_meta` when correlation matters: ``last_meta``
    only reflects the calling thread's most recent completed call and is
    overwritten by the next one.
    """

    data: DataT
    meta: Meta | None = None
