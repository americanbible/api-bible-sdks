import { z } from 'zod';
import { LanguageSchema, CountrySchema } from './common.js';

// Minimal audio-bible shape embedded inside /bibles/{id}. The full schema returned by
// /audio-bibles is AudioBibleSummarySchema in audio-bible.schema.ts.
const EmbeddedAudioBibleSchema = z.object({
  id: z.string(),
  dblId: z.string().optional().nullable(),
  name: z.string(),
  nameLocal: z.string().optional().nullable(),
  description: z.string().optional().nullable(),
  descriptionLocal: z.string().optional().nullable(),
}).passthrough();

/**
 * `divineName` values api.bible documents today. Typed open-ended so a value
 * added later still parses; compare against the known values rather than
 * assuming the list is complete.
 */
export type DivineNameStyle = 'marked' | 'smallCaps' | 'none' | (string & {});

// What a text Bible's content contains. Every flag is optional: a missing flag
// means unknown, not `false`, and `features` itself can be `{}` or absent.
// Passthrough keeps flags added later.
export const TextBibleFeaturesSchema = z.object({
  footnotes: z.boolean().optional(),
  crossReferences: z.boolean().optional(),
  sectionHeadings: z.boolean().optional(),
  poetry: z.boolean().optional(),
  wordsOfJesus: z.boolean().optional(),
  divineName: (z.string() as z.ZodType<DivineNameStyle>).optional(),
  introductions: z.boolean().optional(),
  verseRanges: z.boolean().optional(),
  verseSegments: z.boolean().optional(),
  mappedVerses: z.boolean().optional(),
}).passthrough();

export type TextBibleFeatures = z.infer<typeof TextBibleFeaturesSchema>;

/** The text Bible features that `bibles.list({ features })` can filter on. */
export type TextBibleFeatureFlag =
  | 'footnotes'
  | 'crossReferences'
  | 'sectionHeadings'
  | 'poetry'
  | 'wordsOfJesus'
  | 'introductions'
  | 'verseRanges'
  | 'verseSegments'
  | 'mappedVerses';

export const BibleSchema = z.object({
  id: z.string(),
  dblId: z.string().optional().nullable(),
  abbreviation: z.string(),
  abbreviationLocal: z.string().optional().nullable(),
  name: z.string(),
  nameLocal: z.string().optional().nullable(),
  description: z.string().optional().nullable(),
  descriptionLocal: z.string().optional().nullable(),
  relatedDbl: z.string().nullable().optional(),
  type: z.string(),
  updatedAt: z.string(),
  language: LanguageSchema,
  countries: z.array(CountrySchema),
  audioBibles: z.array(EmbeddedAudioBibleSchema),
  // Returned by /bibles/{id} and by /bibles?include-full-details=true, absent
  // from the plain /bibles listing that shares this schema — hence optional.
  // API.Bible's Terms §7 require displaying both, so they are typed rather than
  // left to passthrough. `info` is null on some Bibles. Mirrors AudioBibleSchema.
  copyright: z.string().optional().nullable(),
  info: z.string().optional().nullable(),
  // Returned on list and single responses. Absent on environments that predate
  // the field.
  features: TextBibleFeaturesSchema.optional(),
}).passthrough();

export type Bible = z.infer<typeof BibleSchema>;

export type BibleListParams = {
  /** Filter by ISO 639-3 language code (e.g. `'eng'`). */
  language?: string;
  /** Filter by Bible abbreviation (e.g. `'BSB'`). */
  abbreviation?: string;
  /** Filter by Bible name (substring match). */
  name?: string;
  /**
   * Restrict to a specific set of Bible IDs. Sent as a CSV on the wire —
   * elements must not contain literal commas. The SDK throws synchronously
   * if any element does.
   */
  ids?: string[];
  /** Include full Bible details (info, copyright, …). Default: `false`. */
  includeFullDetails?: boolean;
  /**
   * Only return Bibles that have every listed feature. Sent as a comma-separated
   * `features` value. Accepts the true/false flags only (see {@link TextBibleFeatureFlag}); the API
   * answers 400 for anything else. An empty array sends nothing.
   */
  features?: TextBibleFeatureFlag[];
};
