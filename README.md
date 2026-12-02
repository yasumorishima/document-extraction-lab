# document-extraction-lab

Experiments and know-how on getting data out of documents (PDFs, scans,
images): methods, comparisons with generative AI, and notes from OSS work.

## Topics

| Topic | What | Status |
| --- | --- | --- |
| [glyph-table](topics/glyph-table/) | PDFs whose text cannot be copied (characters drawn as shapes, or fonts with no Unicode info): a one-time, human-checked glyph→character table, then plain lookups | evaluated on self-made samples and a real public monthly report; three related OSS tools tried ([notes](topics/glyph-table/notes/oss-verification-2026-11.md), [docling](topics/glyph-table/results/docling-2026-11.md)); a small ML reader for the "?" shapes tried and kept out of automatic use ([results, Japanese](topics/glyph-table/results/ml-2026-12.md)); [plain-language explainer (Japanese)](topics/glyph-table/explainer-ja.md) |

All samples here are self-made or public, with their licences recorded next to them.

Author: [yasumorishima](https://github.com/yasumorishima)
