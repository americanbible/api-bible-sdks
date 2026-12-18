import { z } from 'zod';
import { ContentFieldSchema } from './common.js';
import type { ContentRenderingParams } from './content-params.js';

export const VerseSummarySchema = z.object({
  id: z.string(),
  orgId: z.string().optional(),
  bibleId: z.string(),
  bookId: z.string(),
  chapterId: z.string(),
  reference: z.string().optional(),
  position: z.coerce.number().optional(),
}).passthrough();

const VerseNavSchema = z.object({
  id: z.string(),
  number: z.string().optional(),
  bookId: z.string().optional(),
}).passthrough();

// At the first and last verse of a Bible the API returns an empty object rather
// than omitting the key — `previous: {}` on GEN.intro.0, `next: {}` on
// REV.22.21. An empty object is truthy, so passing it through would make
// `if (verse.next)` succeed with no verse to go to. Read it as absent instead,
// which is how chapters and sections already report their boundaries.
const isEmptyObject = (value: unknown): boolean =>
  typeof value === 'object' &&
  value !== null &&
  !Array.isArray(value) &&
  Object.keys(value).length === 0;

const VerseNavFieldSchema = z.preprocess(
  (value) => (isEmptyObject(value) ? undefined : value),
  VerseNavSchema.optional(),
).optional();

export const VerseSchema = VerseSummarySchema.extend({
  content: ContentFieldSchema.optional(),
  verseCount: z.number().optional(),
  copyright: z.string().optional(),
  next: VerseNavFieldSchema,
  previous: VerseNavFieldSchema,
});

export type VerseSummary = z.infer<typeof VerseSummarySchema>;
export type Verse = z.infer<typeof VerseSchema>;

export type VerseGetParams = ContentRenderingParams;
