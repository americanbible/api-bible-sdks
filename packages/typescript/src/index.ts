export { createBibleClient, type BibleClient, type BibleClientConfig } from './client.js';
export {
  type AudioBible,
  type AudioBibleSummary,
  type AudioBibleListParams,
  type AudioBookSummary,
  type AudioBookListParams,
  type AudioBookGetParams,
  type AudioChapterSummary,
  type AudioChapter,
  type AudioChapterGetParams,
  type Timecode,
  type AudioBibleFeatures,
  type AudioBibleFeatureFlag,
  type RecordingStyle,
} from './schemas/audio-bible.schema.js';
export {
  type Bible,
  type BibleListParams,
  type TextBibleFeatures,
  type TextBibleFeatureFlag,
  type DivineNameStyle,
} from './schemas/bible.schema.js';
export {
  ApiError,
  AuthError,
  BadRequestError,
  BibleError,
  InvalidInputError,
  MAX_ERROR_BODY_BYTES,
  NetworkError,
  NotFoundError,
  RateLimitError,
  ServerError,
  ValidationError,
} from './http/errors.js';
export {
  type RetryConfig,
  type ResponseMeta,
  type ResponseObserver,
  type RetryMeta,
  type RetryObserver,
} from './http/fetcher.js';
export { type Book, type BookListParams, type BookGetParams } from './schemas/book.schema.js';
export { type Chapter, type ChapterSummary, type ChapterGetParams } from './schemas/chapter.schema.js';
export { type Passage, type PassageGetParams } from './schemas/passage.schema.js';
export { type ApiResponse, type Meta, type ContentNode } from './schemas/common.js';
// Shared base for ChapterGetParams / VerseGetParams / PassageGetParams /
// SectionGetParams — exported so consumers can name or extend it directly.
export { type ContentRenderingParams } from './schemas/content-params.js';
// `/search` returns one of two disjoint shapes; the guards narrow to whichever
// one came back. See SearchResultSchema's docs in search.schema.ts.
export {
  isKeywordSearchResult,
  isReferenceSearchResult,
  type SearchResult,
  type KeywordSearchResult,
  type ReferenceSearchResult,
  type SearchVerse,
  type SearchPassage,
  type SearchParams,
} from './schemas/search.schema.js';
export { type Section, type SectionSummary, type SectionGetParams } from './schemas/section.schema.js';
export { type Verse, type VerseSummary, type VerseGetParams } from './schemas/verse.schema.js';
