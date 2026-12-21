# Changelog

All notable changes to `americanbible-api-bible-sdk` are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> **Release history.** Versions 1.0.0 through 1.4.0 were developed and dated in
> this repository but never published to PyPI or tagged. 1.5.0 is the first
> release on PyPI; entries before it describe changes no installed user ever saw.

## [Unreleased]

### Added

- `Bible.features` and `AudioBibleSummary.features` (also on `AudioBible`),
  typed as `TextBibleFeatures` and `AudioBibleFeatures`, on list and single
  responses. Every flag is optional because a missing flag means unknown, and
  `features` can be `{}` or absent. Flags added later are kept in `model_extra`.
- A `features` filter on `bibles.list` and `audio_bibles.list` (sync and async),
  sent comma-separated. It is typed `list[TextBibleFeatureFlag]` /
  `list[AudioBibleFeatureFlag]`, spelled as the API spells them.
- Fields api.bible already returned, now typed instead of left in `model_extra`:
  - `AudioBible.copyright` and `info`, which API.Bible's Terms §7 require you
    to display.
  - On `AudioBibleSummary` (and so `AudioBible`): `description_local`,
    `abbreviation_local`, `related_dbl` and `type`. `dbl_id` and `updated_at`
    move here from `AudioBible`, so list results carry them too.
  - On `AudioChapter`: `reference`, `copyright`, `expires_at`, `next` /
    `previous`, `position` (on chapters embedded in a book) and `section` (when
    a book's audio is stored by section).
  - `AudioBook.chapters`, returned with `include_chapters=True`.
  - On `Bible`: `name_local`, `related_dbl` and `audio_bibles`.
  - `ChapterSummary.reference`, `SectionSummary.chapter_id`, and `title` on
    section `next` / `previous` pointers.

### Changed

- Fields that 1.5.0 left in `model_extra` are now typed, so reading them the old
  way changes:
  - Nested values are models, not dicts: `bible.features`, `bible.audio_bibles`,
    `chapter.next` / `previous` and `chapter.section` on audio chapters, and
    `book.chapters` on audio books. Read `chapter.next.id`, not
    `chapter.next["id"]`; `model_dump(by_alias=True)` still gives the API's dicts.
  - Each value lives under its snake_case attribute, so the camelCase spelling no
    longer works as an attribute: use `chapter.expires_at` (now an `int`), not
    `chapter.expiresAt`, and `bible.name_local`, not `bible.nameLocal`.

## [1.5.0] - 2026-11-20

### Added

- **`AsyncBibleClient`**, an asyncio- and trio-compatible client with the same
  constructor and `from_env` arguments, resources, methods (including the
  `*_with_meta` variants), models, errors and observers as `BibleClient`.
  Calls are awaited and the client is closed with `async with` or `aclose()`;
  `http_client` takes an `httpx.AsyncClient`. Retry, timeout, redirect,
  size-cap and api-key behaviour is shared code with the sync client, so the two
  cannot diverge. `last_meta` is per task. See README, "Async".
- `audio_bibles.get_chapter(..., include_timecodes=True)` (sync and async) sends
  `include-timecodes=true`. api.bible returns a chapter's `timecodes` only when
  this is requested, so earlier versions never received them. The default
  (`False`) leaves the request unchanged.
- `Timecode` model (`start`, `end`, `verse_id`), exported from `api_bible`.
- `anyio` (`>=4,<5`) is now a direct dependency. It was already installed
  through httpx; the async client uses it to sleep between retries.
- **Python 3.14** is officially supported: it is tested in CI and listed in the
  package classifiers.
- A documented Python support policy (README, "Supported Python versions"):
  every non-end-of-life CPython is supported, and a version is dropped in the
  next minor release after it reaches end of life.

### Changed

- `AudioChapter.timecodes` is now `list[Timecode] | None`. It was mistyped as
  `list[ContentNode]`, but was never populated because the SDK never requested
  timecodes.
- The `dev` extra is no longer published in the package metadata. The dev
  toolchain is now a PEP 735 dependency group locked in `uv.lock`; contributors
  run `uv sync` (see README, "Development").
- **Client-level `headers` are validated when the client is built.** A header
  name or value that is not an ASCII string raises `InvalidInputError` from the
  constructor; previously the first request failed with httpx's
  `UnicodeEncodeError` or `TypeError`. Per-request `headers` are checked the same
  way before anything is sent. The message names the header but never shows its
  value.

### Removed

- **Python 3.10** support. It reached end of life in October 2026, so
  `requires-python` is now `>=3.11`. No 1.x release supporting 3.10 was ever
  published to PyPI.

### Fixed

- A call on a closed client (after `close()` / `aclose()`, or on a caller-supplied
  `http_client` its owner closed) now raises `InvalidInputError` instead of
  httpx's bare `RuntimeError`, so `except BibleError` catches it. No request is
  sent and no `on_request` event fires. A close during a retry backoff ends the
  call the same way, and so does a close by another thread or task between that
  check and the send.
- **SDK errors can be pickled and copied.** `pickle`, `copy.copy` and
  `copy.deepcopy` raised `TypeError` for `ApiError` and its subclasses and for
  `ValidationError`, which broke passing them between processes
  (`multiprocessing`, Celery, Ray). Every attribute (`status_code`, `body`,
  `retry_after`, `headers`, `errors`, …) survives the round trip.
- **More failures now raise a `BibleError` subclass** instead of escaping as a
  built-in exception:
  - an id or `api_key` that is not a `str` (e.g. `bibles.get(123)`, a `bytes`
    key) raises `InvalidInputError` (the key's value is never echoed);
  - a response body nested too deeply to decode raises `ApiError` for a 2xx
    (previously `RecursionError`), and a 5xx with such a body is now retried as a
    `ServerError`;
  - a redirect whose `Location` has an invalid host (e.g. `http://xn--/`) no
    longer raises `idna.IDNAError` or `httpx.InvalidURL`. A 300 or 305 raises
    the usual redirect `ApiError`; a 301, 302, 303, 307 or 308, whose `Location`
    httpx parses itself, raises `NetworkError` like any other invalid `Location`
    URL.

### Security

- **The api-key is sent only to the API's own origin.** When a caller-supplied
  `http_client` has an `auth=` that makes its own requests (e.g. fetching a token
  from another host), those requests no longer receive the `api-key` header. The
  key is set only on requests whose scheme, host and port match the API request.

### Documentation

- The README "Error handling" example no longer expects `NotFoundError` for an
  unknown Bible ID. api.bible answers that with 403, which the SDK raises as
  `AuthError`. The example now uses a missing verse (404) and explains the 403
  causes.

## [1.4.0] - 2026-10-09

### Added

- **`RequestEvent.route` and `RetryEvent.route`** carry the endpoint's path
  template (e.g. `/bibles/{bible_id}/chapters/{chapter_id}`), a low-cardinality
  label for metrics. `path` still holds the concrete ids. The README
  Observability example now tags by `route`; tagging by `path` created one
  time series per id.
- **`RequestEvent.call_id` and `RetryEvent.call_id`** are shared by every
  event from one logical call, so retried attempts can be grouped to measure
  end-to-end latency including retries.
- **Structured log fields.** Every `api_bible` log record now carries
  `api_bible_*` attributes (method, path, route, call_id, attempt, status_code,
  reason, …) via `extra=`, so JSON log handlers can facet on them. Logs still
  never include the api-key, query string or response bodies.
- **`ApiError.headers`** keeps the response headers (lower-cased names) for
  support and debugging, e.g. a request-id header. `Set-Cookie`, `Location`,
  `Content-Location` and any header whose value contains the api-key are
  dropped. `None` for `NetworkError`.

### Fixed

- **Empty, whitespace-only, `.` and `..` ids now raise `InvalidInputError`**
  naming the offending parameter, without sending a request. Previously
  `bibles.get("")` silently called the list endpoint (`/bibles/`) and failed
  with a confusing `ValidationError`, and `..` ids were normalized away by httpx
  (`bibles.get("..")` requested `/v1`).
- **An oversized response now emits a `RequestEvent`** (`error="response too
  large"`) before the `ApiError` propagates. Previously that attempt was
  invisible to `on_request`.

### Security

- **The api-key no longer sits in a local variable during a request.** It is
  applied at send time by an `httpx.Auth` whose `repr` is redacted, instead of
  living in a `headers` dict inside `Transport.request`. Error trackers that
  capture frame locals (e.g. Sentry) may not scrub a hyphenated `api-key` name.
  The key still always wins over client-level, per-request and caller
  `http_client` headers, redirects are still never followed, and an `auth=` on a
  caller-supplied `http_client` still runs.

## [1.3.1] - 2026-10-08

### Security

- **The api-key can no longer leak through an invalid-header error.** A key with
  a trailing newline or surrounding spaces (typical of a key read from a file or
  a Kubernetes secret) made h11 reject the header with a message quoting its
  value, which surfaced verbatim in `NetworkError` after three pointless
  retries. Surrounding whitespace is now stripped from `api_key`, and a key with
  interior whitespace, control, or non-ASCII characters raises
  `InvalidInputError` without echoing it. An illegal header value (including a
  per-request `headers` value) now fails once with a `NetworkError` that names
  no value, and the key is redacted from any other transport error message.

## [1.3.0] - 2026-08-26

Closes the parity gap with the TypeScript SDK's 2.0.0 schema fixes. Two of those
four bugs existed here too, and the shared contract-case table had drifted so
that neither could be caught — the two missing cases are added below.

### Added

- `Bible.copyright` and `Bible.info` are now typed. Both are returned by
  `bibles.get` and by `bibles.list(include_full_details=True)`, and both are the
  fields API.Bible's Terms §7 require you to display — previously they reached
  consumers only through `model_extra`.
- `SearchPassage.content`, `.verse_count`, and `.copyright`, all returned by the
  API and previously unmodelled.
- Contract cases `verses.get.boundary` and `search.reference`, mirroring the
  TypeScript case table. Their absence is why the two fixes below went unnoticed:
  `GEN.1.1` never reaches either edge of a Bible, and the keyword search case
  cannot reach the reference branch.

### Fixed

- **`verses.get` no longer raises at the first and last verse of a Bible.** The
  API returns `next: {}` / `previous: {}` there rather than omitting the key, and
  `_Nav.id` was required, so `REV.22.21` and `GEN.intro.0` failed to validate.
  `id` is now optional. Chapters and sections omit the key instead and were
  unaffected, though they share the model.

### Removed

- **`SearchPassage.text`**, which the API never sends — a passage carries
  `content`; it is `SearchVerse` that carries `text`. The attribute was always
  `None`, and the real content was landing in `model_extra`. Read `.content`
  instead. (A breaking change in a minor release, made only because 1.3.0 was
  never published; see the note at the top.)

### Changed

- **Redirects are refused explicitly.** `follow_redirects=False` is now set per
  request rather than relying on the httpx default, so a caller-supplied
  `http_client` that enables redirects can no longer cause the `api-key` header
  to be resent to another host. A 3xx response raises `ApiError` naming the
  redirect target's origin; previously it fell through to the response parser
  and surfaced as a misleading "empty response body" error. Not retried.
- **License changed from MIT to Apache License 2.0.** Apache 2.0 adds an express
  patent grant and a patent-retaliation clause that MIT does not provide.
  Copyright remains American Bible Society. No earlier version was published to
  PyPI, so every PyPI release is Apache-2.0. Earlier commits of this repository
  remain available under MIT.

## [1.2.0] - 2026-07-08

### Added

- `RequestEvent.headers`: the response headers are now handed to the `on_request`
  observer, so an application can read rate-limit headers (e.g.
  `X-RateLimit-Remaining`) and throttle proactively. `None` when the attempt
  received no response (timeout or transport failure).
- `ConflictError` (409) and `UnprocessableEntityError` (422) exception classes.
  Both are subclasses of `ApiError`, so existing `except ApiError` handlers are
  unaffected; they are not retried.

### Changed

- A `2xx` response with an empty body or a non-JSON `Content-Type` now raises a
  precise `ApiError` (e.g. naming the unexpected content type) instead of a
  generic JSON decode failure. Such responses are not retried.

## [1.1.0] - 2026-06-30

### Added

- Per-request `headers` argument on every resource method, merged into that
  single request (and unable to override the `api-key`). Lets callers propagate a
  distributed-tracing context (`traceparent`) or correlation id without a separate
  client.
- `max_response_bytes` (default 10 MiB) on `BibleClient` and `BibleClient.from_env`.
  Responses are now streamed and read under this cap, so an over-large or hostile
  body is aborted mid-stream with an `ApiError` instead of being buffered whole.
  Pass `None` to disable the cap.
- `on_retry` observer (and the `RetryEvent`/`RetryObserver` types) on `BibleClient`
  and `BibleClient.from_env`. Fired once per retry, just before the backoff sleep,
  with the scheduled `delay_ms`, the failure `reason`, and the server's
  `retry_after_ms` hint — so retries and backoff are observable, which the
  per-attempt `on_request` hook can't express.
- `Meta.fums_token` (and `Meta.fums_no_script`): typed fields for the current
  api.bible FUMS `fumsToken` response key, which earlier releases exposed only as
  an undeclared passthrough field.

### Documentation

- Document that the `sections` endpoints return `404` (`NotFoundError`) for a book
  or chapter with no section data, rather than an empty list.

## [1.0.0]

Initial public release.

- Synchronous `BibleClient` with attribute-style resources (`bibles`, `books`,
  `chapters`, `verses`, `passages`, `sections`, `audio_bibles`, `search`).
- API-key authentication via constructor or `BibleClient.from_env`
  (`API_BIBLE_KEY`, falling back to `BIBLE_API_KEY`).
- Automatic retries with full-jitter exponential backoff, honoring `Retry-After`
  and bounded by a total-time budget (`RetryConfig`).
- Connection-pool timeouts fail fast rather than retrying.
- Typed Pydantic v2 response models and a granular exception hierarchy.
- FUMS response metadata via `last_meta` and `*_with_meta` methods.

[Unreleased]: https://github.com/americanbible/api-bible-sdks/compare/py-v1.5.0...main
[1.5.0]: https://github.com/americanbible/api-bible-sdks/releases/tag/py-v1.5.0
