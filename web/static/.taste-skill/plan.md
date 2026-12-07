software (AI tool for beekeepers: page type software, site-kind software)
deal: hero collage (UI), palette swap-pastels (a cool putty-blue ground and one deep teal accent: the calm of a field notebook, so the three class colours of the analysis stay the only bright marks on the page), type geist (Geist has the Vietnamese subset; first pairing kept), nav-centre, footer-dark, close-type, rhythm dark-band, buttons arrow, mark initial, lit ground sky, effect silk-folds in the hero frame, moment liquid-type in the statement section

voice card: a beekeeper's field notebook written by an engineer: short Vietnamese sentences, numbers measured by the repo, every claim says on what data it was measured.

hero — h1 names the category and the buyer; the hard fact: a 10-minute recording analysed in N seconds, one verdict per 2 seconds; picture: the app window (real recordings with their verdict chips) + small result card stepping in (UI, object 1 of 3) — 1 screen
#phan-tich — app-frame, the live analyzer: 38 recordings beside the open analysis (verdict, 2-second strip over the spectrogram, hand labels, what to do), upload when the server runs — object 2 of 3 — 1 screen (2 at 768 and 390)
#cach-dung — three step cards (use): the recording files, the lanes diagram (one recording, ResNet50 + the classifier, three lanes, pulsing), the hive check list — use + diagram — 1 screen
#tuyen-bo — statement with the liquid-type moment (the one moment: a short line the pointer ripples, nothing else moves in the section) — type — 1 screen
#doc-ket-qua — dark band, split-text-left: how to read a result (faded windows, hover, CSV) in plain words; picture: the verdict window (three verdicts, each with what to do) — object 3 of 3 — 1 screen
#cau-hoi — faq: opening the hive, recording length, microphone placement, privacy, computer needed — calm — 1 screen
footer.closing — close-type (main action "Phân tích bản ghi"), footer-dark — 1 screen

main action: "Phân tích bản ghi" → #phan-tich (nav, hero, close)
numbers: every number is filled by web/build_page.py from reports/results.json and web/static/data/index.json
user rule: the page is for using the app only; no accuracy scores, hand labels or model comparison (those live in README, docs and the Notion article)
