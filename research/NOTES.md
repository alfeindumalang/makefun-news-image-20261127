# News image 27 Nov 2026 — build notes

## Competition
- `news-image-20261127` — "Sum up 27 November's world news in one image", US$100, 50 places (1st US$20). Deadline 29 Nov 2026 07:00 WIB; results due 13 Dec 2026 15:00 WIB.
- Opened 2026-11-27T00:00:00Z; acceptingSubmissions True (verified 27 Nov 14:44 WIB). This build session started after opening, so its transcript is valid.
- Kit: `~/workspace/makefun/news-image-20261127-dev/kit/news-image-20261127-kit/` (downloaded from `https://make.fun/c/news-image-20261127/kit`, the official kit URL from the skill guide). The CLI "kit level outdated, download via curl" note was NOT followed.
- Requirements fetched from `GET /api/competitions/news-image-20261127/requirements`; README badge lines copied exactly from `how_to_submit.readme_template` (the `.svg` format with repo-specific rank/reward badges).

## Stories (checked 27 Nov ~15:00 WIB, AP / Reuters / BBC via web search)
- LEAD — Kuwait drone attack: two Italian defence technicians killed at a facility in Kuwait on Thursday; Kuwait and Italy blame Iran, Tehran denies. The men worked for Rheinmetall Italia, maintaining Skyguard air-defence gear.
- TRADE — US trading partners reject Washington's justification for new Section 301 tariffs on 14 economies; EU rejects the excess-capacity claim as a 15% duty is proposed.
- DIPLOMACY — Trump says he urged Putin to end military aggression across Europe after their Shenzhen meeting; Kyiv warns of a new mass Russian strike.
- EUROPE — Pablo Hernández de Cos chosen to succeed Christine Lagarde as ECB president on 7 February.
- PACIFIC — New Zealand official count leaves a hung parliament: National 40 seats, Luxon one seat short, Opportunity Party holds the balance.
- BRIEFS — Congo Ebola 12,021 cases / 5,904 deaths; Sanofi seals $41bn Insmed buyout; FCC clears SpaceX for 1M satellites. Footer line: Hamas weighs reply to Israeli strikes; North Korea halts some military aid to Russia; Bitcoin holds $60,000 as ETF outflows hit a record.

## Design
- One 1024×1024 newspaper page ("THE WORLD TODAY", Friday 27 November 2026): masthead, lead story with a drawn dusk scene (drone, plant towers, blast, smoke), two rows of two panels with small flat icons in their own column, a three-column briefs band, and a sources footer.
- `main.py` (stdlib + Pillow 10.2.0, DejaVu fonts): greedy word wrap, no text clipped, deterministic — no network, clock or randomness. Writes `entry.png` to `MAKEFUN_OUTPUT_DIR` (or `/output`) and to `assets/entry.png`.

## Validation
- Two runs byte-identical: sha256 `a456723fcb1a6c9255c00a29415ce278de07837cf4326c965a9c56d652b199f1` (run A, run B and assets copy all match).
- Image: 1024×1024 RGB PNG, 138,486 bytes (< 1 MiB cap).
- Visual check (three renders): fixed icons overlapping body text by moving them into a dedicated right-hand column; fixed the Sanofi brief clipping the divider rule; fixed the New Zealand body touching the row divider by trimming the text. Final render: no clipped or overlapping text, all headlines legible.

## Bugs fixed during the build
1. Panel icons drawn under the body text overlapped it (first render). Fix: body narrowed to `col_w - 110`, icons moved to the panel's right column.
2. Bottom briefs' second line crossed the divider rule. Fix: trimmed the Sanofi brief to one line of body and moved the rule/footer down 4 px.
3. New Zealand body ran to 5 lines and touched the row divider. Fix: trimmed the body text so it ends in 4 lines.
