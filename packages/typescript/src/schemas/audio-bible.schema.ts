import { z } from 'zod';
import { LanguageSchema, CountrySchema } from './common.js';

export const AudioChapterSummarySchema = z.object({
  id: z.string(),
  bibleId: z.string(),
  number: z.string(),
  bookId: z.string(),
  // Returned by the chapters list and chapter detail endpoints, but omitted
  // when this schema is reused for AudioBookSummary.chapters under
  // include-chapters. Same reuse trap ChapterSummarySchema avoids by leaving
  // reference to ChapterSchema.
  reference: z.string().optional(),
  // Sent on the chapters embedded under include-chapters.
  position: z.coerce.number().optional(),
}).passthrough();

export type AudioChapterSummary = z.infer<typeof AudioChapterSummarySchema>;

// `start` / `end` are seconds into the chapter audio, sent as 3-decimal
// strings (e.g. "4.240"). `verseId` is usually one verse but can be a range
// when one recording covers several verses (e.g. "GEN.1.6-GEN.1.7"), so a
// lookup by a single verse ID can miss.
const TimecodeSchema = z.object({
  start: z.string(),
  end: z.string(),
  verseId: z.string(),
}).passthrough();

export type Timecode = z.infer<typeof TimecodeSchema>;

const AudioChapterNavSchema = z.object({
  id: z.string(),
  bookId: z.string(),
  // Audio Bibles disagree on this one: some return "2", others return 2. The
  // text-side chapter nav and AudioChapterSummary.number are always strings, so
  // coerce rather than leaking the union to callers. Coercion (not a union with
  // .transform) because Fetcher.get pins a schema's input type to its output
  // type, and z.coerce is runtime-only — same reason expiresAt below uses it.
  number: z.coerce.string(),
}).passthrough();

// Present only when the chapter's book is stored as audio sections. Names the
// section that `resourceUrl` plays, which can begin in the previous chapter.
const AudioChapterSectionSchema = z.object({
  id: z.string(),
  firstVerseId: z.string(),
  lastVerseId: z.string(),
}).passthrough();

export const AudioChapterSchema = AudioChapterSummarySchema.extend({
  // Re-narrowed: the chapter detail endpoint always sends `reference`. Only the
  // embedded AudioBookSummary.chapters shape omits it, so leaving the summary's
  // `.optional()` to flow through here would push a null check onto every
  // getChapter caller for a field they always receive.
  reference: z.string(),
  resourceUrl: z.string(),
  // Present only when the request sets `includeTimecodes` and api.bible has
  // timecode data for the chapter.
  timecodes: z.array(TimecodeSchema).optional(),
  section: AudioChapterSectionSchema.optional(),
  expiresAt: z.coerce.number(),
  next: AudioChapterNavSchema.optional(),
  previous: AudioChapterNavSchema.optional(),
  copyright: z.string().optional().nullable(),
});

export type AudioChapter = z.infer<typeof AudioChapterSchema>;

export const AudioBookSummarySchema = z.object({
  id: z.string(),
  bibleId: z.string(),
  abbreviation: z.string(),
  name: z.string(),
  nameLong: z.string().optional().nullable(),
  chapters: z.array(AudioChapterSummarySchema).optional(),
}).passthrough();

export type AudioBookSummary = z.infer<typeof AudioBookSummarySchema>;

/**
 * `recordingStyle` values api.bible documents today. Typed open-ended so a
 * value added later still parses.
 */
export type RecordingStyle = 'drama' | 'non-drama' | (string & {});

// What an audio Bible contains. As with TextBibleFeaturesSchema, a missing flag
// means unknown, and `features` itself can be `{}` or absent.
export const AudioBibleFeaturesSchema = z.object({
  timecodes: z.boolean().optional(),
  sections: z.boolean().optional(),
  recordingStyle: (z.string() as z.ZodType<RecordingStyle>).optional(),
}).passthrough();

export type AudioBibleFeatures = z.infer<typeof AudioBibleFeaturesSchema>;

/** The audio Bible features that `audioBibles.list({ features })` can filter on. */
export type AudioBibleFeatureFlag = 'timecodes' | 'sections';

export const AudioBibleSummarySchema = z.object({
  id: z.string(),
  dblId: z.string().optional().nullable(),
  abbreviation: z.string().nullable(),
  abbreviationLocal: z.string().optional().nullable(),
  language: LanguageSchema,
  countries: z.array(CountrySchema),
  name: z.string(),
  nameLocal: z.string().optional().nullable(),
  description: z.string().optional().nullable(),
  descriptionLocal: z.string().optional().nullable(),
  relatedDbl: z.string().optional().nullable(),
  type: z.string().nullable(),
  updatedAt: z.string().nullable(),
  // On list and single responses (list calls parse this summary schema).
  features: AudioBibleFeaturesSchema.optional(),
}).passthrough();

export type AudioBibleSummary = z.infer<typeof AudioBibleSummarySchema>;

export const AudioBibleSchema = AudioBibleSummarySchema.extend({
  copyright: z.string().optional().nullable(),
  info: z.string().optional().nullable(),
});

export type AudioBible = z.infer<typeof AudioBibleSchema>;

export type AudioBibleListParams = {
  /** Filter by ISO 639-3 language code (e.g. `'eng'`). */
  language?: string;
  /** Filter by abbreviation. */
  abbreviation?: string;
  /** Filter by name (substring match). */
  name?: string;
  /**
   * Restrict to a specific set of audio Bible IDs. Sent as a CSV on the wire —
   * elements must not contain literal commas. The SDK throws synchronously
   * if any element does.
   */
  ids?: string[];
  /** Include full audio Bible details (copyright, info, …). Default: `false`. */
  includeFullDetails?: boolean;
  /**
   * Only return audio Bibles that have every listed feature. Sent as a comma-separated
   * `features` value. Accepts the true/false flags only (`timecodes`, `sections`); the API
   * answers 400 for anything else. An empty array sends nothing.
   */
  features?: AudioBibleFeatureFlag[];
};

export type AudioBookListParams = {
  includeChapters?: boolean;
  includeChaptersAndSections?: boolean;
};

export type AudioBookGetParams = {
  includeChapters?: boolean;
};

export type AudioChapterGetParams = {
  /**
   * Request verse-level `timecodes`. They are returned only when this is
   * `true` and api.bible has timecode data for the chapter. Default: `false`.
   */
  includeTimecodes?: boolean;
};
