# ブログの追記（2026-12-26、所有者の OK を得て Zenn・Qiita・DEV.to に入れた）

入れる場所：① は冒頭の「作ったものと結果はすべて公開しています」の行の下、② は「## まとめ」の直前。本文のほかの所は変えない（11 月の結果としてそのまま残す）。
Zenn・Qiita・`notes/blog-draft-zenn-2026-11.md` は同じ文、DEV.to は英語。

## 日本語

### ①

**2026-12-26 追記**：ほかの公的統計 7 種類にも広げた結果を、「まとめ」の前に足しました。それより前の数字は、11 月に測ったときのままです。

### ②

## 追記：ほかの公的統計 7 種類でも「黙った誤り」0。ただし、そこまでに何度も間違えた

![](https://raw.githubusercontent.com/yasumorishima/document-extraction-lab/main/topics/glyph-table/images/readme/fig-status.png)

記事を出したあと、「人口推計」以外の資料にも広げました。毎月勤労統計、労働力調査、機械受注統計、宿泊旅行統計などです。

最初はうまくいきませんでした。表の罫線やグラフの一部を、「・」や「－」という字だと読んでしまうのです。グラフの丸い印が「る」として帳簿に入ってしまい、一度に 800 字以上を間違えたこともありました。人口推計では出なかった間違いです。

そこで、間違いの原因を 1 つずつ調べて規則を直し、直すたびに、まだ読んでいないページで確かめました。合格の基準は、このときも読む前に決めています。不合格になった回も、そのまま記録に残しています。

いちばん新しい 2 回の評価では、まだ読んでいなかった 404 ページ・約 66 万字で、黙った誤りは 0 でした。読めずに残った字は 2.4% です。資料によって差があり、少ないもので 0.9%、多いもので 15.6% でした。

読めない字を減らすのにいちばん効いたのは、難しい工夫ではなく、**読みたい資料と同じ種類の号を帳簿に足す**ことでした。一度読んだ 164 ページで試すと、1 号足しただけで、読めない字が 44% 減りました。

ただし、この数字には条件があります。

- 帳簿は、PDF に元から入っている文字の情報を使って作りました。**正しい帳簿があるときの成績**です。AI の下書きを人が確認して作った帳簿では、この 404 ページを測っていません
- 人の確認なしに、AI だけで帳簿を作るのは、まだ安全とは言えません。6 回試して、安全の基準に届いたのは 1 回だけでした
- 人口推計と同じように、文字のある PDF を自分で「形だけ」に変えて試しています。元から形だけの PDF では、「?」がもっと増えることがあります
- ページは無作為に選んだものではなく、マイナスの多い表を選んで入れた分があります。それを除くと、読めない字は 2.7% です

資料ごとの結果と、不合格だった回の記録は、[README](https://github.com/yasumorishima/document-extraction-lab/tree/main/topics/glyph-table) にまとめています。

追記の資料の出典：「毎月勤労統計調査」（厚生労働省）、「労働力調査」「人口推計」（総務省統計局）、「機械受注統計調査」（内閣府）、「宿泊旅行統計調査」と訪日客の消費動向調査（観光庁）、「四半期別法人企業統計調査」（財務省）を加工して作成。

## English (DEV.to)

### ①

**Update, 2026-12-26**: I extended this to seven public statistics reports; the results are in a new section before the Summary. All numbers before that section are as measured in November.

### ②

## Update: 0 silent errors on seven public statistics reports, after many mistakes on the way

![404 unread pages: 0 silent errors, 2.4% left unread](https://raw.githubusercontent.com/yasumorishima/document-extraction-lab/main/topics/glyph-table/images/readme/fig-status-en.png)

After publishing this post I moved on to reports other than the Population Estimates: the monthly labour survey, the labour force survey, machinery orders, overnight travel statistics and others.

It did not work at first. The method read parts of ruled lines and charts as characters such as "・" and "－". Once a round chart marker got into the table as the character る, which caused more than 800 errors in one go. None of this had come up in the Population Estimates.

So I traced the cause of each mistake, fixed the rule, and checked every fix on pages the method had not read before. As before, I set the pass criteria before reading. The rounds that failed are kept on record.

In the two latest evaluations, 404 pages not read before (about 660,000 characters) had 0 silent errors. 2.4% of the characters were left unread. This varies by report, from 0.9% to 15.6%.

What reduced the unread characters most was nothing clever: **add an issue of the same report to the table**. On 164 pages I had already read, adding one issue cut the unread characters by 44%.

These numbers come with conditions:

- The table was made from the text the PDFs already contain. These are **results with a correct table**. I have not measured these 404 pages with a table drafted by AI and checked by a person
- Letting AI build the table with no human check is not safe yet. Of 6 attempts, only 1 met the safety criterion
- As with the Population Estimates, I turned normal PDFs into shapes myself. PDFs that were shapes to begin with may give more "?"
- The pages were not picked at random; some were chosen because their tables are full of minus signs. Without those, 2.7% is left unread

Results by report and the records of the failed rounds are in the [README](https://github.com/yasumorishima/document-extraction-lab/tree/main/topics/glyph-table) (in Japanese).

Sources for this update, processed by me: Monthly Labour Survey (Ministry of Health, Labour and Welfare), Labour Force Survey and Population Estimates (Statistics Bureau of Japan), Machinery Orders (Cabinet Office), Overnight Travel Statistics Survey and the survey of visitor spending (Japan Tourism Agency), quarterly Financial Statements Statistics of Corporations by Industry (Ministry of Finance).
