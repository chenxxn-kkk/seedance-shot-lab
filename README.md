# Seedance Shot Lab

[简体中文](README.zh-CN.md)

Watch four published Seedance 2.5 shots, then try a single-variable experiment based on the shot you care about. Each card opens the original footage and offers two new prompts, timed review points, a keep/reject rubric and a budget. The local ledger answers a production question the sticker price leaves open: **how much did each usable shot actually cost?**

| Play Callirra's published MP4 | Format | Open the experiment card | Estimated credits/take |
|---|---|---|---:|
| [Fragrance orbit](https://callirra.com/videos/fresh-media/seedance-2.5/seedance25-fragrance-orbit-showcase.mp4) | 5 s · 16:9 | [Does a cap notch stay in place during a camera orbit?](cards/prism-turntable.md) | 60 |
| [Rainy underpass choreography](https://callirra.com/videos/fresh-media/seedance-2.5/seedance25-street-choreography-showcase.mp4) | 6 s · 9:16 | [Can two couriers cross without exchanging props?](cards/platform-crossing.md) | 72 |
| [Clockwork botanical seed](https://callirra.com/videos/fresh-media/seedance-2.5/seedance25-botanical-clock-showcase.mp4) | 8 s · 1:1 | [Can a folded iris open without gaining a petal?](cards/paper-iris.md) | 96 |
| [Coastal kitchen at first light](https://callirra.com/videos/fresh-media/seedance-2.5/seedance25-coastal-kitchen-showcase.mp4) | 10 s · 16:9 | [Will a foreground action hand attention to a distant boat?](cards/counter-to-quay.md) | 120 |

All four source studies used Seedance 2.5 Standard, text-to-video, 720p. Callirra publishes the footage, source prompts and settings. The linked experiments are new proposals. Eight setup previews were checked in a signed-out browser on **2026-11-29**. No A/B generations or settled invoices were available for this release. Callirra is the provider of both the example footage and the prices used here. Budget figures use its first-party rate card. [Source gallery](https://callirra.com/seedance2.5#seedance-first-party) · [Evidence and verification](EVIDENCE.md)

## Run one comparison

1. Open a card. Watch the original on the provider's site. Expand **View prompt** under its exact title to see the source recipe.
2. Read the card's three scoring targets and veto before generating. Open **setup A** or **setup B**. Each link fills the generator with the full original English experiment prompt, model, resolution, duration and aspect ratio. Compare the displayed credit estimate with the card. Only a signed-in subscriber can submit a generation.
3. Keep audio off, use no references, leave the remaining settings fixed and record any change. For three pairs, alternate the order **AB, BA, AB**. Use a fresh ledger for each independent shoot so extra attempts can be counted against the correct baseline.
4. Hide the prompt labels during review. Give takes neutral IDs, keep a private ID-to-variant key, then score at the card's timestamps. Record the settled debit and any refund after revealing the key. Three pairs are a small comparison. Run counts and acceptance scores belong beside any reported preference.

Cards, budgets and the ledger run offline with Python 3.9 or newer and the standard library. The source MP4s, public setup previews and provider checkout require internet access.

~~~sh
python lab.py list
python lab.py budget prism-turntable --pairs 3
python lab.py check
~~~

For the vial experiment, three pairs mean six 5-second takes × 12 credits/s = **360 credits**. At the public reference of US$0.01/credit, that is **US$3.60**. If all credits in a Max-L annual plan are consumed, the allocation is **360 × US$1,430.40 / (18,000 × 12) = US$2.384** before checkout tax. Unused credits raise the effective acquisition cost per consumed credit. These figures describe planned attempts. [Generation rates](https://callirra.com/advantages/seedance) · [USD plan prices](https://callirra.com/advantages) · [Monthly credit reset](https://callirra.com/pricing)

## Record settled takes

The ledger stores one local row per attempt. Use one database per experiment session or campaign. Give each attempt its own ID. Record the quote shown before generation, gross debits and any returned credits. For a concluded failed job with no output, use `--no-output` with its actual debit and refund. If the outcome or refund is pending, wait for settlement. A delivered clip is usable when all three scores are at least 1, the total is at least 5/6, and the card veto is clear. Pass `--veto` if you observed the veto condition.

The following is a **synthetic worked example**. It creates `demo.sqlite3` in the current directory. Use different IDs in a new database for your own work.

~~~sh
python lab.py record prism-turntable A --take demo-a1 --quoted 60 --debited 60 --scores 1,1,1 --db demo.sqlite3
python lab.py record prism-turntable A --take demo-a2 --quoted 60 --debited 60 --scores 2,2,1 --db demo.sqlite3
python lab.py record prism-turntable B --take demo-b1 --quoted 60 --debited 60 --refunded 60 --no-output --db demo.sqlite3
python lab.py record prism-turntable B --take demo-b2 --quoted 60 --debited 60 --scores 2,2,2 --db demo.sqlite3
python lab.py summary --plan yearly --db demo.sqlite3
python lab.py export --db demo.sqlite3 > takes.csv
~~~

In this example there are four attempts, two extra attempts beyond the first A and B, two usable clips and 180 net credits. Usable yield is **50%**. Each usable clip absorbs **90 credits**, or **US$0.5960** on the full-utilisation Max-L annual basis. Extra attempts count every attempt after the first within each variant, including planned replicates. With zero keeps, cost per usable shot is undefined and the ledger shows `n/a`. The CSV preserves the individual scores, gross debits, refunds and notes. For a measured cash cost, multiply credits per usable clip by your actual cost per consumed credit over the same purchase period.

## Sources and reuse

[cases.json](cases.json) contains source links, those sources' disclosed settings, original experiment prompts in English and Chinese, review targets and the published pricing inputs. `python lab.py render` rebuilds the eight readable cards. `python lab.py check --online` also compares the current public showcase metadata against the manifest and issues a HEAD request for each source MP4. `python -B -m unittest -v` exercises the setup links, budget arithmetic and ledger offline.

The [MIT license](LICENSE) covers this project's original code and editorial text. The linked footage, original provider prompts, site assets and platform marks belong to their respective owners. All videos play from the provider's domain.
