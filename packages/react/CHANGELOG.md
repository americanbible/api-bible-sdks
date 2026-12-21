# Changelog

All notable changes to `@americanbible/api-bible-sdk-react` are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `useAudioChapter(audioBibleId, chapterId, params?)` accepts
  `{ includeTimecodes: true }` and passes it to `audioBibles.getChapter`, so the
  chapter's `timecodes` are requested. Changing the flag refetches. Passing
  `params` requires `@americanbible/api-bible-sdk` 2.1.0; without `params` the
  hook works on any 2.x core. Release core 2.1.0 first, then raise this
  package's peer and dev dependency to `^2.1.0`.
- `useBibles` and `useAudioBibles` pass the core's new `features` filter
  through, and the `features` blocks appear on the Bibles they return. Both
  need core 2.1.0; the re-exported types (`TextBibleFeatures`,
  `AudioBibleFeatures`, …) come from the core.

## [1.1.0] - 2026-11-11

### Security

- The `@americanbible/api-bible-sdk` peer dependency now requires `^2.0.2`
  (was `^2.0.1`). Core 2.0.2 moves its `zod` dependency to 4.x as a security
  fix, so installing this release pulls in a patched core. No React SDK code
  changes were needed.

### Added

- `AsyncResource` has a new `meta` field. The content hooks (`useVerse`,
  `useChapter`, `usePassages`, `useSection`, `useSearch`, `useAudioChapter`)
  return the response's `meta`, so apps can report `meta.fumsToken` to FUMS
  without bypassing the hooks. `meta` resets with `data` when the inputs change.
  The list and metadata hooks return `meta: undefined`. The README has a new
  FUMS section.

### Changed

- `meta` is a required field on `AsyncResource` (`meta: Meta | undefined`), so
  code that builds an `AsyncResource` by hand no longer typechecks until it adds
  `meta`. Test mocks are the usual case, e.g.
  `vi.mocked(usePassages).mockReturnValue({ data, meta: undefined, error: undefined, ... })`.
  Code that only reads hook results is unaffected.

## [1.0.0] - 2026-10-14

First public release. Requires `react` 18 or 19 and `@americanbible/api-bible-sdk`
`^2.0.1` as peer dependencies (2.0.1 fixes browser requests failing with
`Illegal invocation` in every earlier core release); ships no runtime
dependencies of its own.
Licensed under the Apache License 2.0.

### Added

- `ApiBibleProvider` and `useApiBible` — build (or accept) one shared client and
  hand it to the tree. `useApiBible()` is also the escape hatch for any endpoint
  without a dedicated hook.
- Proxy-first configuration: omit `apiKey` and point `baseUrl` at your own
  backend so the real key never reaches the browser. A relative path
  (`'/api/bible'`) is resolved against the page origin. In development, the
  provider warns when a real key is used in a browser against api.bible
  (default or explicit `*.api.bible` URL), and when neither `apiKey` nor
  `baseUrl` is set (every request would fail with an `AuthError`). Each warning
  logs once per provider, including under StrictMode.
- Resource hooks, each a thin wrapper over the matching core method:
  - Bibles: `useBibles(params?)`, `useBible(bibleId)`
  - Books and chapters: `useBooks(bibleId, params?)`,
    `useChapters(bibleId, bookId)`, `useChapter(bibleId, chapterId, params?)`
  - Verses and passages: `useVerses(bibleId, chapterId)`,
    `useVerse(bibleId, verseId, params?)`,
    `usePassages(bibleId, passageId, params?)`
  - Sections: `useSectionsForBook(bibleId, bookId)`,
    `useSectionsForChapter(bibleId, chapterId)`,
    `useSection(bibleId, sectionId, params?)`
  - Search: `useSearch(bibleId, params, options?)`, with `options.debounceMs`
    for search-as-you-type. Narrow the result with the re-exported
    `isKeywordSearchResult` / `isReferenceSearchResult`: a keyword query returns
    pagination plus `verses`, a scripture reference returns `passages`.
  - Audio: `useAudioBibles(params?)`, `useAudioBible(audioBibleId)`,
    `useAudioBooks(audioBibleId, params?)`,
    `useAudioBook(audioBibleId, bookId, params?)`,
    `useAudioChapters(audioBibleId, bookId)`,
    `useAudioChapter(audioBibleId, chapterId)` (presigned, expiring
    `resourceUrl`; call `refetch()` for a fresh one).
- A uniform `AsyncResource<T>` result on every hook: `data`, `error` (a typed
  `BibleError` subclass), `status`, `isLoading` (first load for the current
  inputs), `isFetching` (includes background refetches), and `refetch()`. The
  last successful `data` is kept through a refetch and through a failed refetch;
  changing an input (an id, params) resets `data` to `undefined` at once, even
  while a `debounceMs` wait is pending, so one input's result is never shown, or
  paired with an error, for another. `status: 'loading'` / `isFetching` cover a
  pending debounce as well as a request in flight.
- Request cancellation on unmount and on input change, and in-flight
  de-duplication: components requesting the same endpoint and params at the same
  time share one network call, cancelled only when the last one unmounts.
  StrictMode's dev remount rejoins the in-flight request instead of issuing a
  second one. Providers handed the same `client` share requests too.
- `onSettled` provider prop — one telemetry event per network request
  (`{ resourceKey, outcome, durationMs, error? }`), covering retries and
  failures such as `ValidationError` that the core's `onResponse` / `onRetry`
  never see. `resourceKey` never carries ids, params, or URLs; `error.message` /
  `error.body` are the API's response and may name the requested resource (an
  `AuthError` names the Bible ID). An event goes to the provider whose hook
  issued the request.
- Re-exports every type and error class from `@americanbible/api-bible-sdk`, so
  `instanceof NotFoundError` works from a single import. Values are re-exported
  by name, so a Server Component can import from the package in Next.js webpack
  builds (Next 15's default `next build`, Next 16's `next build --webpack`).
- Verified under React 18 and 19, StrictMode, and server-side rendering
  (`renderToString` issues no request and logs no warning).
