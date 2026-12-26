# document-extraction-lab

書類（PDF・スキャン・画像）からデータを取り出す実験室です。方法を作り、生成 AI や OSS と同じものさしで比べ、結果をそのまま公開しています。
*Experiments and know-how on getting data out of documents (PDFs, scans, images): methods, comparisons with generative AI, and notes from OSS work.*

### いまのテーマ：文字が取れない PDF を「字形の帳簿」で読む

[![しくみのアニメーション](topics/glyph-table/images/readme/how-it-works.gif)](topics/glyph-table/)

- 見た目は文字なのに、コピーしても文字が出てこない PDF を読む方法です。
- 最初の1か月分だけ「形 → 字」の帳簿を作れば（AI が下書きし、人が確認）、あとは無料・毎回同じ結果で読めます。
- 自信のない形は「?」で残します。まだ読んでいなかった公的統計 7 種類・404 ページ（約 66 万字）で「黙った誤り」は 0、読めない字は 2.4% でした（PDF の文字データから正しい帳簿を作れた場合。その後、別の資料では誤りが見つかり、原因を直しました。AI の下書きを人が確認した帳簿では、まだ測っていません。[いまの実力](topics/glyph-table/#いまの実力2026-12-26)）。

👉 [図で見る説明（README）](topics/glyph-table/) ・ [プログラムを書かない人向けの説明](topics/glyph-table/explainer-ja.md)

## Topics

| Topic | What | Status |
| --- | --- | --- |
| [glyph-table](topics/glyph-table/) | PDFs whose text cannot be copied (characters drawn as shapes, or fonts with no Unicode info): a one-time, human-checked glyph→character table, then plain lookups | evaluated on self-made samples and more than ten public statistics reports ([current results](topics/glyph-table/results/signs-2026-12.md)); three related OSS tools tried ([notes](topics/glyph-table/notes/oss-verification-2026-11.md), [docling](topics/glyph-table/results/docling-2026-11.md)); a small ML reader for the "?" shapes tried and kept out of automatic use ([results, Japanese](topics/glyph-table/results/ml-2026-12.md)); [plain-language explainer (Japanese)](topics/glyph-table/explainer-ja.md) |

All samples here are self-made or public, with their licences recorded next to them.

Author: [yasumorishima](https://github.com/yasumorishima)
