import { describe, it, expect, vi } from "vitest";
import { createBibleClient } from "../src/client.js";
import { InvalidInputError, NotFoundError } from "../src/http/errors.js";

const AUDIO_BIBLE_ID = "105a06b6146d11e7-01";
const BOOK_ID = "GEN";
const CHAPTER_ID = "GEN.1";

function mockResponse(status: number, body: unknown): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    text: () => Promise.resolve(JSON.stringify(body)),
  } as unknown as Response;
}

const mockLanguage = {
  id: "eng",
  name: "English",
  nameLocal: "English",
  script: "Latin",
  scriptDirection: "LTR",
};

const mockAudioBibleSummary = {
  id: AUDIO_BIBLE_ID,
  abbreviation: "WEB",
  language: mockLanguage,
  countries: [{ id: "US", name: "United States" }],
  name: "World English Bible",
  type: "audio",
  updatedAt: "2021-01-01T00:00:00.000Z",
};

const mockAudioBible = {
  ...mockAudioBibleSummary,
  copyright: "Public Domain",
  info: "<p>Additional info</p>",
};

const mockChapterSummary = {
  id: CHAPTER_ID,
  bibleId: AUDIO_BIBLE_ID,
  number: "1",
  bookId: BOOK_ID,
  reference: "Genesis 1",
};

const mockAudioChapter = {
  ...mockChapterSummary,
  resourceUrl: "https://cdn.example.com/audio/GEN.1.mp3?sig=abc123",
  timecodes: [
    // Seconds as 3-decimal strings, the shape api.bible sends.
    { start: "4.160", end: "10.100", verseId: "GEN.1.1" },
    { start: "10.100", end: "16.240", verseId: "GEN.1.2" },
  ],
  expiresAt: 1700000000,
  next: { id: "GEN.2", bookId: BOOK_ID, number: "2" },
  previous: { id: "intro.GEN", bookId: BOOK_ID, number: "intro" },
};

const mockBookSummary = {
  id: BOOK_ID,
  bibleId: AUDIO_BIBLE_ID,
  abbreviation: "Gen",
  name: "Genesis",
  nameLong: "The First Book of Moses, called Genesis",
};

function makeClient(fetchFn: typeof globalThis.fetch) {
  return createBibleClient({
    apiKey: "test-key",
    fetch: fetchFn,
    retry: { maxAttempts: 1 },
  });
}

describe("AudioBiblesResource", () => {
  describe("list", () => {
    it("returns a typed AudioBibleSummary array", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: [mockAudioBibleSummary], meta: {} }),
        );
      const { data } = await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.list();

      expect(data).toHaveLength(1);
      expect(data[0].id).toBe(AUDIO_BIBLE_ID);
      expect(data[0].name).toBe("World English Bible");
    });

    it("calls the correct URL path", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list();

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe("https://rest.api.bible/v1/audio-bibles");
    });

    it("sends language query param", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list({
        language: "eng",
      });

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("language=eng");
    });

    it("sends abbreviation and name query params", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list({
        abbreviation: "WEB",
        name: "World English Bible",
      });

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("abbreviation=WEB");
      expect(calledUrl).toContain("name=World+English+Bible");
    });

    it("joins ids array into a comma-separated query param", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list({
        ids: ["id-one", "id-two"],
      });

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("ids=id-one%2Cid-two");
    });

    it("throws synchronously when an ids[] element contains a comma", () => {
      const fetchFn = vi.fn();
      const client = makeClient(fetchFn as unknown as typeof fetch);
      expect(() => client.audioBibles.list({ ids: ["ok-id", "bad,id"] })).toThrow(/contains a comma/);
      expect(() => client.audioBibles.list({ ids: ["ok-id", "bad,id"] })).toThrow(InvalidInputError);
      expect(fetchFn).not.toHaveBeenCalled();
    });

    it("sends include-full-details boolean param", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list({
        includeFullDetails: true,
      });

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("include-full-details=true");
    });

    it("does not append query params when called with no options", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list();

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).not.toContain("?");
    });

    it("serializes includeFullDetails=false (not omitted)", async () => {
      // Regression for the per-method-builder refactor: a `false` is meaningful
      // and must be transmitted; only `undefined` should be omitted.
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list({
        includeFullDetails: false,
      });

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("include-full-details=false");
    });
  });

  describe("get", () => {
    it("returns a typed AudioBible with copyright and info", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockAudioBible, meta: {} }),
        );
      const { data } = await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.get(AUDIO_BIBLE_ID);

      expect(data.id).toBe(AUDIO_BIBLE_ID);
      expect(data.copyright).toBe("Public Domain");
      expect(data.info).toBe("<p>Additional info</p>");
    });

    it("calls the correct URL path", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockAudioBible, meta: {} }),
        );
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.get(
        AUDIO_BIBLE_ID,
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe(
        `https://rest.api.bible/v1/audio-bibles/${AUDIO_BIBLE_ID}`,
      );
    });

    it("propagates NotFoundError for unknown audio bible ID", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(404, { message: "Resource not found." }),
        );
      await expect(
        makeClient(fetchFn as unknown as typeof fetch).audioBibles.get(
          "unknown-id",
        ),
      ).rejects.toBeInstanceOf(NotFoundError);
    });
  });

  describe("listBooks", () => {
    it("returns a typed AudioBookSummary array", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: [mockBookSummary], meta: {} }),
        );
      const { data } = await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.listBooks(AUDIO_BIBLE_ID);

      expect(data).toHaveLength(1);
      expect(data[0].id).toBe(BOOK_ID);
      expect(data[0].name).toBe("Genesis");
    });

    it("calls the correct URL path", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.listBooks(
        AUDIO_BIBLE_ID,
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe(
        `https://rest.api.bible/v1/audio-bibles/${AUDIO_BIBLE_ID}/books`,
      );
    });

    it("sends include-chapters boolean param", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.listBooks(
        AUDIO_BIBLE_ID,
        { includeChapters: true },
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("include-chapters=true");
    });

    // Embedded chapters omit `reference` and add `position`, unlike the ones
    // the chapters endpoints return. The include-chapters tests above assert
    // only on the URL and mock an empty data array, so nothing exercised the
    // embedded shape until now.
    it("parses embedded chapters, which carry no reference", async () => {
      const bookWithChapters = {
        ...mockBookSummary,
        chapters: [
          { id: "GEN.1", bibleId: AUDIO_BIBLE_ID, bookId: BOOK_ID, number: "1", position: 0 },
          { id: "GEN.2", bibleId: AUDIO_BIBLE_ID, bookId: BOOK_ID, number: "2", position: 1 },
        ],
      };
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [bookWithChapters], meta: {} }));
      const { data } = await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.listBooks(AUDIO_BIBLE_ID, { includeChapters: true });

      expect(data[0].chapters).toHaveLength(2);
      expect(data[0].chapters![0].id).toBe("GEN.1");
      expect(data[0].chapters![0].reference).toBeUndefined();
    });

    it("sends include-chapters-and-sections boolean param", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.listBooks(
        AUDIO_BIBLE_ID,
        { includeChaptersAndSections: true },
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("include-chapters-and-sections=true");
    });

    it("serializes includeChapters=false (not omitted)", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.listBooks(
        AUDIO_BIBLE_ID,
        { includeChapters: false },
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("include-chapters=false");
    });
  });

  describe("getBook", () => {
    it("returns a typed AudioBookSummary", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockBookSummary, meta: {} }),
        );
      const { data } = await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.getBook(AUDIO_BIBLE_ID, BOOK_ID);

      expect(data.id).toBe(BOOK_ID);
      expect(data.nameLong).toBe(
        "The First Book of Moses, called Genesis",
      );
    });

    it("calls the correct URL path", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockBookSummary, meta: {} }),
        );
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.getBook(
        AUDIO_BIBLE_ID,
        BOOK_ID,
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe(
        `https://rest.api.bible/v1/audio-bibles/${AUDIO_BIBLE_ID}/books/${BOOK_ID}`,
      );
    });

    it("sends include-chapters boolean param", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockBookSummary, meta: {} }),
        );
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.getBook(
        AUDIO_BIBLE_ID,
        BOOK_ID,
        { includeChapters: true },
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toContain("include-chapters=true");
    });
  });

  describe("listChapters", () => {
    it("returns a typed AudioChapterSummary array", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: [mockChapterSummary], meta: {} }),
        );
      const { data } = await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.listChapters(AUDIO_BIBLE_ID, BOOK_ID);

      expect(data).toHaveLength(1);
      expect(data[0].id).toBe(CHAPTER_ID);
      expect(data[0].reference).toBe("Genesis 1");
    });

    it("calls the correct URL path", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
      await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.listChapters(AUDIO_BIBLE_ID, BOOK_ID);

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe(
        `https://rest.api.bible/v1/audio-bibles/${AUDIO_BIBLE_ID}/books/${BOOK_ID}/chapters`,
      );
    });
  });

  describe("getChapter", () => {
    it("returns a typed AudioChapter with resourceUrl, timecodes, and expiresAt", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, {
            data: mockAudioChapter,
            meta: { fumsId: "fums-456" },
          }),
        );
      const { data, meta } = await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.getChapter(AUDIO_BIBLE_ID, CHAPTER_ID);

      expect(data.id).toBe(CHAPTER_ID);
      expect(data.resourceUrl).toBe(
        "https://cdn.example.com/audio/GEN.1.mp3?sig=abc123",
      );
      expect(data.timecodes).toHaveLength(2);
      expect(data.timecodes![0].verseId).toBe("GEN.1.1");
      expect(data.expiresAt).toBe(1700000000);
      expect(data.next?.id).toBe("GEN.2");
      expect(data.previous?.id).toBe("intro.GEN");
      expect(meta?.fumsId).toBe("fums-456");
    });

    it("calls the correct URL path", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockAudioChapter, meta: {} }),
        );
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.getChapter(
        AUDIO_BIBLE_ID,
        CHAPTER_ID,
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe(
        `https://rest.api.bible/v1/audio-bibles/${AUDIO_BIBLE_ID}/chapters/${CHAPTER_ID}`,
      );
    });

    it("sends include-timecodes=true when includeTimecodes is true", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockAudioChapter, meta: {} }),
        );
      const { data } = await makeClient(
        fetchFn as unknown as typeof fetch,
      ).audioBibles.getChapter(AUDIO_BIBLE_ID, CHAPTER_ID, {
        includeTimecodes: true,
      });

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe(
        `https://rest.api.bible/v1/audio-bibles/${AUDIO_BIBLE_ID}/chapters/${CHAPTER_ID}?include-timecodes=true`,
      );
      expect(data.timecodes?.[0]).toEqual({
        start: "4.160",
        end: "10.100",
        verseId: "GEN.1.1",
      });
    });

    it("sends include-timecodes=false when includeTimecodes is false", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockAudioChapter, meta: {} }),
        );
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.getChapter(
        AUDIO_BIBLE_ID,
        CHAPTER_ID,
        { includeTimecodes: false },
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe(
        `https://rest.api.bible/v1/audio-bibles/${AUDIO_BIBLE_ID}/chapters/${CHAPTER_ID}?include-timecodes=false`,
      );
    });

    it("sends no query string for an empty params object", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(200, { data: mockAudioChapter, meta: {} }),
        );
      await makeClient(fetchFn as unknown as typeof fetch).audioBibles.getChapter(
        AUDIO_BIBLE_ID,
        CHAPTER_ID,
        {},
      );

      const calledUrl = (fetchFn.mock.calls[0] as [string])[0];
      expect(calledUrl).toBe(
        `https://rest.api.bible/v1/audio-bibles/${AUDIO_BIBLE_ID}/chapters/${CHAPTER_ID}`,
      );
    });

    it("still accepts an AbortSignal as the third argument (legacy form)", async () => {
      const fetchFn = vi.fn();
      const controller = new AbortController();
      controller.abort();

      await expect(
        makeClient(fetchFn as unknown as typeof fetch).audioBibles.getChapter(
          AUDIO_BIBLE_ID,
          CHAPTER_ID,
          controller.signal,
        ),
      ).rejects.toThrow();
      expect(fetchFn).not.toHaveBeenCalled();
    });

    it("honours the signal when passed after params", async () => {
      const fetchFn = vi.fn();
      const controller = new AbortController();
      controller.abort();

      await expect(
        makeClient(fetchFn as unknown as typeof fetch).audioBibles.getChapter(
          AUDIO_BIBLE_ID,
          CHAPTER_ID,
          { includeTimecodes: true },
          controller.signal,
        ),
      ).rejects.toThrow();
      expect(fetchFn).not.toHaveBeenCalled();
    });

    it("aborts an in-flight request when the signal follows params", async () => {
      const controller = new AbortController();
      const fetchFn = vi.fn().mockImplementation(
        (_url: string, init: RequestInit) =>
          // The fetcher bridges the caller's signal into its own controller, so
          // this inner signal aborts only if the caller's signal reached it.
          new Promise((_, reject) => {
            init.signal!.addEventListener("abort", () => {
              const e = new Error("The operation was aborted");
              e.name = "AbortError";
              reject(e);
            });
            queueMicrotask(() => controller.abort());
          }),
      );

      const err = (await makeClient(
        fetchFn as unknown as typeof fetch,
      )
        .audioBibles.getChapter(
          AUDIO_BIBLE_ID,
          CHAPTER_ID,
          { includeTimecodes: true },
          controller.signal,
        )
        .catch((e: unknown) => e)) as Error;

      expect(err.name).toBe("AbortError");
      expect((fetchFn.mock.calls[0] as [string])[0]).toContain(
        "?include-timecodes=true",
      );
    });

    it("propagates NotFoundError for unknown chapter ID", async () => {
      const fetchFn = vi
        .fn()
        .mockResolvedValue(
          mockResponse(404, { message: "Resource not found." }),
        );
      await expect(
        makeClient(fetchFn as unknown as typeof fetch).audioBibles.getChapter(
          AUDIO_BIBLE_ID,
          "GEN.999",
        ),
      ).rejects.toBeInstanceOf(NotFoundError);
    });
  });
});

// API-2029: the audio side of the features block. List calls parse
// AudioBibleSummarySchema, so the field has to be there, not only on the full
// AudioBible.
describe("AudioBible.features", () => {
  const fullFeatures = { timecodes: true, sections: false, recordingStyle: "drama" };

  async function listWith(...bibles: object[]) {
    const fetchFn = vi
      .fn()
      .mockResolvedValue(mockResponse(200, { data: bibles, meta: {} }));
    return (await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list()).data;
  }

  it("parses a full block on list and get", async () => {
    const [listed] = await listWith({ ...mockAudioBibleSummary, features: fullFeatures });
    expect(listed.features).toEqual(fullFeatures);

    const fetchFn = vi.fn().mockResolvedValue(
      mockResponse(200, { data: { ...mockAudioBible, features: fullFeatures }, meta: {} }),
    );
    const { data } = await makeClient(fetchFn as unknown as typeof fetch).audioBibles.get(
      AUDIO_BIBLE_ID,
    );
    expect(data.features?.recordingStyle).toBe("drama");
  });

  it("parses an empty block and a missing one", async () => {
    const [empty, absent] = await listWith(
      { ...mockAudioBibleSummary, features: {} },
      mockAudioBibleSummary,
    );
    expect(empty.features).toEqual({});
    expect(empty.features).not.toHaveProperty("timecodes");
    expect(absent.features).toBeUndefined();
  });

  it("keeps flags and recordingStyle values it does not know", async () => {
    const [bible] = await listWith({
      ...mockAudioBibleSummary,
      features: { recordingStyle: "choral", music: true },
    });
    expect(bible.features?.recordingStyle).toBe("choral");
    expect(bible.features).toHaveProperty("music", true);
  });

  it("sends the features filter as a comma-separated value", async () => {
    const fetchFn = vi.fn().mockResolvedValue(mockResponse(200, { data: [], meta: {} }));
    await makeClient(fetchFn as unknown as typeof fetch).audioBibles.list({
      features: ["timecodes", "sections"],
    });
    const calledUrl = new URL((fetchFn.mock.calls[0] as [string])[0]);
    expect(calledUrl.searchParams.get("features")).toBe("timecodes,sections");
  });
});

describe("AudioChapter fields from the API reference", () => {
  it("parses the section an audio chapter plays", async () => {
    const section = { id: "LUK.S40", firstVerseId: "LUK.7.36", lastVerseId: "LUK.8.3" };
    const fetchFn = vi.fn().mockResolvedValue(
      mockResponse(200, { data: { ...mockAudioChapter, section }, meta: {} }),
    );
    const { data } = await makeClient(fetchFn as unknown as typeof fetch).audioBibles.getChapter(
      AUDIO_BIBLE_ID,
      CHAPTER_ID,
    );
    expect(data.section).toEqual(section);
  });

  it("parses the position of chapters embedded in a book", async () => {
    const book = {
      id: BOOK_ID,
      bibleId: AUDIO_BIBLE_ID,
      abbreviation: "Gen",
      name: "Genesis",
      chapters: [{ id: CHAPTER_ID, bibleId: AUDIO_BIBLE_ID, bookId: BOOK_ID, number: "1", position: 1 }],
    };
    const fetchFn = vi.fn().mockResolvedValue(mockResponse(200, { data: book, meta: {} }));
    const { data } = await makeClient(fetchFn as unknown as typeof fetch).audioBibles.getBook(
      AUDIO_BIBLE_ID,
      BOOK_ID,
      { includeChapters: true },
    );
    expect(data.chapters?.[0].position).toBe(1);
    expect(data.chapters?.[0].reference).toBeUndefined();
  });
});
