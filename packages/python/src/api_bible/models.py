"""Pydantic v2 response models.

Grouped in one module by design (not one file per entity). Every model allows
unknown fields (``extra="allow"``) so additive API changes never break
consumers, and accepts both the API's camelCase keys and the snake_case
attribute names (``populate_by_name``).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict, Field, field_validator

__all__ = [
    "ApiResponse",
    "Result",
    "Meta",
    "Language",
    "Country",
    "ContentNode",
    "Bible",
    "TextBibleFeatures",
    "TextBibleFeatureFlag",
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
    "AudioBibleFeatures",
    "AudioBibleFeatureFlag",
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
    """A next/previous navigation pointer.

    ``id`` is optional because at the first and last verse of a Bible the API
    sends ``next: {}`` / ``previous: {}`` rather than omitting the key, and a
    required ``id`` made ``verses.get`` raise there. Chapters and sections omit
    the key instead, so they were never affected — but this model is shared with
    them, and an empty pointer is harmless to accept.
    """

    id: str | None = None
    number: str | None = None
    book_id: str | None = Field(default=None, alias="bookId")
    # Set on section pointers, which carry no number.
    title: str | None = None


class TextBibleFeatures(_Model):
    """What a text Bible's content contains.

    Every flag is optional: ``None`` means api.bible doesn't know, not ``False``.
    ``divine_name`` is ``"marked"``, ``"smallCaps"`` or ``"none"`` today and is
    typed ``str`` so a value added later still parses. Flags added later are kept
    as extra fields.
    """

    footnotes: bool | None = None
    cross_references: bool | None = Field(default=None, alias="crossReferences")
    section_headings: bool | None = Field(default=None, alias="sectionHeadings")
    poetry: bool | None = None
    words_of_jesus: bool | None = Field(default=None, alias="wordsOfJesus")
    divine_name: str | None = Field(default=None, alias="divineName")
    introductions: bool | None = None
    verse_ranges: bool | None = Field(default=None, alias="verseRanges")
    verse_segments: bool | None = Field(default=None, alias="verseSegments")
    mapped_verses: bool | None = Field(default=None, alias="mappedVerses")


class AudioBibleFeatures(_Model):
    """What an audio Bible contains.

    As with :class:`TextBibleFeatures`, ``None`` means unknown.
    ``recording_style`` is ``"drama"`` or ``"non-drama"`` today.
    """

    timecodes: bool | None = None
    sections: bool | None = None
    recording_style: str | None = Field(default=None, alias="recordingStyle")


# The flags ``bibles.list(features=...)`` and ``audio_bibles.list(features=...)``
# accept, spelled as the API spells them. The API answers 400 for anything else.
TextBibleFeatureFlag = Literal[
    "footnotes",
    "crossReferences",
    "sectionHeadings",
    "poetry",
    "wordsOfJesus",
    "introductions",
    "verseRanges",
    "verseSegments",
    "mappedVerses",
]
AudioBibleFeatureFlag = Literal["timecodes", "sections"]


class _AudioBibleRef(_Model):
    """An audio Bible as embedded in a text Bible's ``audio_bibles``."""

    id: str
    dbl_id: str | None = Field(default=None, alias="dblId")
    name: str | None = None
    name_local: str | None = Field(default=None, alias="nameLocal")
    description: str | None = None
    description_local: str | None = Field(default=None, alias="descriptionLocal")


class Bible(_Model):
    id: str
    name: str
    dbl_id: str | None = Field(default=None, alias="dblId")
    abbreviation: str | None = None
    abbreviation_local: str | None = Field(default=None, alias="abbreviationLocal")
    name_local: str | None = Field(default=None, alias="nameLocal")
    description: str | None = None
    description_local: str | None = Field(default=None, alias="descriptionLocal")
    related_dbl: str | None = Field(default=None, alias="relatedDbl")
    language: Language | None = None
    countries: list[Country] = Field(default_factory=list)
    type: str | None = None
    updated_at: str | None = Field(default=None, alias="updatedAt")
    audio_bibles: list[_AudioBibleRef] = Field(default_factory=list, alias="audioBibles")
    # ``{}`` or absent where api.bible has no feature data.
    features: TextBibleFeatures | None = None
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
    # Sent by the chapters list, not by the chapters embedded in a book.
    reference: str | None = None
    position: int | None = None


class Chapter(ChapterSummary):
    verse_count: int | None = Field(default=None, alias="verseCount")
    content: ContentField | None = None
    copyright: str | None = None
    next: _Nav | None = None
    previous: _Nav | None = None


class VerseSummary(_Model):
    id: str
    org_id: str | None = Field(default=None, alias="orgId")
    bible_id: str = Field(alias="bibleId")
    book_id: str = Field(alias="bookId")
    chapter_id: str = Field(alias="chapterId")
    reference: str | None = None


class Verse(VerseSummary):
    content: ContentField | None = None
    verse_count: int | None = Field(default=None, alias="verseCount")
    copyright: str | None = None
    next: _Nav | None = None
    previous: _Nav | None = None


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
    chapter_id: str | None = Field(default=None, alias="chapterId")
    title: str | None = None
    first_verse_id: str | None = Field(default=None, alias="firstVerseId")
    last_verse_id: str | None = Field(default=None, alias="lastVerseId")
    first_verse_org_id: str | None = Field(default=None, alias="firstVerseOrgId")
    last_verse_org_id: str | None = Field(default=None, alias="lastVerseOrgId")


class Section(SectionSummary):
    content: ContentField | None = None
    verse_count: int | None = Field(default=None, alias="verseCount")
    copyright: str | None = None
    next: _Nav | None = None
    previous: _Nav | None = None


class AudioBibleSummary(_Model):
    id: str
    name: str
    dbl_id: str | None = Field(default=None, alias="dblId")
    name_local: str | None = Field(default=None, alias="nameLocal")
    description: str | None = None
    description_local: str | None = Field(default=None, alias="descriptionLocal")
    abbreviation: str | None = None
    abbreviation_local: str | None = Field(default=None, alias="abbreviationLocal")
    related_dbl: str | None = Field(default=None, alias="relatedDbl")
    language: Language | None = None
    countries: list[Country] = Field(default_factory=list)
    type: str | None = None
    updated_at: str | None = Field(default=None, alias="updatedAt")
    # On list and single responses. ``{}`` or absent where api.bible has no data.
    features: AudioBibleFeatures | None = None


class AudioBible(AudioBibleSummary):
    relations: list[Bible] | None = None
    # API.Bible's Terms §7 require displaying both, as for a text Bible.
    copyright: str | None = None
    info: str | None = None


class AudioBook(_Model):
    id: str
    bible_id: str = Field(alias="bibleId")
    abbreviation: str | None = None
    name: str | None = None
    name_long: str | None = Field(default=None, alias="nameLong")
    audio: str | None = None
    # Present with ``include_chapters=True``.
    chapters: list[AudioChapter] | None = None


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


class _AudioNav(_Nav):
    """An audio chapter's next/previous pointer.

    Some audio Bibles send ``number`` as an int (``2``), others as a string, so
    it is read as a string either way, matching the text side.
    """

    @field_validator("number", mode="before")
    @classmethod
    def _number_as_str(cls, value: object) -> object:
        return str(value) if isinstance(value, int) and not isinstance(value, bool) else value


class _AudioSection(_Model):
    """The audio section a chapter's ``resource_url`` plays.

    Set only when the book is stored as audio sections, which can begin in the
    previous chapter.
    """

    id: str
    first_verse_id: str = Field(alias="firstVerseId")
    last_verse_id: str = Field(alias="lastVerseId")


class AudioChapter(_Model):
    id: str
    bible_id: str = Field(alias="bibleId")
    book_id: str = Field(alias="bookId")
    number: str | None = None
    # Sent by the chapters list and chapter detail. Chapters embedded in a book
    # send ``position`` instead.
    reference: str | None = None
    position: int | None = None
    resource_url: str | None = Field(default=None, alias="resourceUrl")
    # Unix time (seconds) at which ``resource_url`` stops working.
    expires_at: int | None = Field(default=None, alias="expiresAt")
    # Present only when requested with ``include_timecodes=True`` and api.bible
    # has timecode data for the chapter.
    timecodes: list[Timecode] | None = None
    section: _AudioSection | None = None
    copyright: str | None = None
    next: _AudioNav | None = None
    previous: _AudioNav | None = None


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
