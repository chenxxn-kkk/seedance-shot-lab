"""Read the shot cards, price a shoot, and track settled takes. Python 3.9+."""
import argparse
import csv
import json
import re
import sqlite3
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))
CARDS = {c["id"]: c for c in DATA["cards"]}
PRICE = DATA["pricing"]
D = Decimal
GENERATOR = "https://callirra.com/seedance2.5"
FIELDS = ("take_id", "recorded_on", "case_id", "variant", "quoted", "debited", "refunded",
          "outcome", "score_1", "score_2", "score_3", "veto", "usable", "note")
SCHEMA = """CREATE TABLE IF NOT EXISTS takes (
    take_id TEXT PRIMARY KEY, recorded_on TEXT, case_id TEXT, variant TEXT,
    quoted INTEGER, debited INTEGER, refunded INTEGER, outcome TEXT,
    score_1 INTEGER, score_2 INTEGER, score_3 INTEGER, veto INTEGER, usable INTEGER, note TEXT
)"""


def prompt(card, variant, lang="en"):
    return card["prompt"][lang] + " " + card["variant_clauses"][variant][lang]


def generator_url(card, variant):
    return GENERATOR + "?" + urlencode({**card["settings"], "prompt": prompt(card, variant)}) + "#generator"


def unit_prices():
    monthly = PRICE["max_l_monthly_credits"]
    prices = {"reference": D(PRICE["reference_usd_per_credit"])}
    for name, months in (("monthly", 1), ("quarterly", 3), ("yearly", 12)):
        prices[name] = D(PRICE["max_l_prices_usd"][name]) / (monthly * months)
    return prices


def single_quote(card):
    return card["settings"]["duration"] * PRICE["credits_per_output_second"]


def md_card(card, lang):
    def tr(en, zh):
        return en if lang == "en" else zh
    source = card["source"]
    spec = card["settings"]
    q = single_quote(card)
    name = card["id"]
    src = source["title"]
    lines = [
        "# " + card["title"][lang], "",
        ("[English](" if lang == "zh" else "[简体中文](") + name + (".md)" if lang == "zh" else ".zh.md)"),
        "", card["brief"][lang], "",
        "## " + tr("Watch the published study", "观看官网已发布的成片"), "",
        f"**{src}** · Seedance 2.5 Standard · 720p · {spec['duration']} s · {spec['aspect_ratio']} · " + tr("text to video", "文生视频"),
        "", source["description"][lang],
        "", tr("Open **View prompt** under this title on the source page to read the published prompt. The study is credited to Callirra.", "在来源页找到该英文片名，展开「查看提示词 / View prompt」可读到官网原词。原片署名 Callirra。"),
        "", f"[{tr('Play source MP4', '播放官方 MP4')}]({source['mp4']}) · [{tr('Source and original prompt', '来源和原提示词')}]({source['page']})",
        "", "## " + tr("Run the paired experiment", "做一组对照实验"), "",
        card["control"][lang], "",
        tr("Use text only and keep audio generation off. Both setup links load the same English base prompt with the selected variant appended. Keep every other option identical within the pair.",
           "使用纯文本并关闭音频生成。两个链接都预填相同英文基础提示词，末尾各附一条变量句。同一对中的其他选项保持一致。"),
        "", "**" + tr("Shared prompt", "共用提示词（中文为对照译文）") + "**", "", "> " + card["prompt"][lang],
    ]
    for variant in ("A", "B"):
        lines += ["", "**" + variant + "**  " + card["variant_clauses"][variant][lang],
                  "", f"[{tr('Open setup', '打开预填配置')} {variant}]({generator_url(card, variant)})"]
    lines += ["", "## " + tr("Watch points", "逐段检查"), "",
              "| " + tr("Seconds | What to inspect", "秒数 | 观察点") + " |", "|---|---|"]
    for t in card["timeline"]:
        lines.append(f"| {t['start']}–{t['end']} | {t['action'][lang]} |")
    lines += ["", "## " + tr("Acceptance criteria", "验收规则"), "",
              tr("Score each axis 0, 1 or 2. Give 2 when the target holds throughout its interval, 1 for a local defect that preserves the action, and 0 when the target is absent or continuity breaks. Keep a take with at least 5/6, no zero and no veto.",
                 "逐项评 0、1、2 分。目标在观察时段内始终成立给 2 分；有局部瑕疵但动作仍成立给 1 分；目标缺失或连续性断裂给 0 分。总分至少 5/6、单项均非零且未触发否决才算可用。"), ""]
    for r in card["rubric"]:
        lines.append("- **" + r["axis"][lang] + "** — " + r["target"][lang])
    lines += ["", "**" + tr("Veto", "否决条件") + "** — " + card["veto"][lang],
              "", "## " + tr("Budget and results", "预算与结果"), "",
              tr(f"{spec['duration']} s × 12 = **{q} credits per take**. One A/B pair costs {2*q} credits on the public rate card. Three pairs budget {6*q} credits before refunds or extra takes.",
                 f"{spec['duration']} 秒 × 12 = **每次 {q} 积分**。按公开费率，一组 A/B 预算 {2*q} 分，三组为 {6*q} 分。额外补拍和退款另行记录。"),
              "", tr("The source clip has no public invoice attached. These original variants have no submitted runs or scores in this release. Record settled debits, refunds and scores in the ledger after your own run.",
                     "原片未附公开账单。本库的原创变体未提交生成，也没有评分。完成自己的实验后可在台账中登记实际扣分、退款和评分。"),
              "", f"[{tr('Rate evidence', '费率来源')}]({PRICE['rates_source']}) · [{tr('Recording instructions','记录方法')}](" + ("../README.md#record-settled-takes" if lang=="en" else "../README.zh-CN.md#登记已结算的样片") + ")", ""]
    return "\n".join(lines)


def verify(online):
    assert len(CARDS) == len(DATA["cards"]) and len(CARDS) >= 3
    if online:
        with urlopen(GENERATOR, timeout=25) as response:
            source = response.read().decode()
        assert 'id="seedance-first-party"' in source, "Source gallery anchor has changed"
        bundle_tag = re.search(r'<script[^>]+src="(/_next/static/[^"]+/seedance2\.5/page-[^"]+\.js)"', source)
        assert bundle_tag, "Public gallery bundle changed; inspect the current source page"
        with urlopen(urljoin(GENERATOR, bundle_tag[1]), timeout=25) as response:
            bundle = response.read().decode()
    for c in CARDS.values():
        spec = c["settings"]
        assert re.fullmatch(r"[a-z0-9-]+", c["id"])
        assert c["experiment_status"] == "unrun" and len(c["rubric"]) == 3
        assert c["source"]["page"] == GENERATOR + "#seedance-first-party"
        assert spec["model"] == "seedance-2.5" and spec["mode"] == "text-to-video"
        assert spec["resolution"] == "720p" and 4 <= spec["duration"] <= 30
        assert spec["aspect_ratio"] in ("16:9", "9:16", "1:1")
        bound = 0
        for t in c["timeline"]:
            assert t["start"] == bound and t["end"] > bound
            bound = t["end"]
        assert bound == spec["duration"] and set(c["variant_clauses"]) == {"A", "B"}
        assert c["variant_clauses"]["A"] != c["variant_clauses"]["B"]
        for lang, suffix in (("en", ".md"), ("zh", ".zh.md")):
            path = ROOT / "cards" / (c["id"] + suffix)
            assert path.read_text(encoding="utf-8") == md_card(c, lang), f"Stale card: {path.name}"
        if online:
            mp4 = c["source"]["mp4"]
            assert mp4.startswith("https://callirra.com/videos/fresh-media/seedance-2.5/")
            assert mp4.removeprefix("https://callirra.com") in source
            meta = re.search(r'(\{"id":"' + re.escape(c["source"]["asset_id"]) + r'",[^{}]*?),"poster_path"', bundle)
            assert meta, f"Public asset metadata changed: {mp4}"
            recorded = json.loads(meta[1] + "}")
            assert recorded["model"] == spec["model"] and recorded["mode"].replace("_", "-") == spec["mode"]
            assert recorded["resolution"] == spec["resolution"] and recorded["duration_seconds"] == spec["duration"]
            assert recorded["aspect_ratio"] == spec["aspect_ratio"] and urljoin(GENERATOR, recorded["output_path"]) == mp4
            with urlopen(Request(mp4, method="HEAD"), timeout=25) as r:
                assert r.status == 200 and r.headers.get_content_type() == "video/mp4", mp4
    print(f"OK: {len(CARDS)} studies, {2*len(CARDS)} original variants, 2 languages.")


def nonnegative(value):
    try:
        n = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("enter a whole number")
    if n < 0:
        raise argparse.ArgumentTypeError("must be zero or greater")
    return n


def scores(value):
    if not re.fullmatch(r"[012],[012],[012]", value):
        raise argparse.ArgumentTypeError("provide three comma-separated scores from 0 to 2")
    return tuple(int(x) for x in value.split(","))


def budget(case_id, pairs):
    if not pairs:
        raise ValueError("pairs must be at least one")
    credits = single_quote(CARDS[case_id])
    print("Basis: public rate card, Seedance 2.5 Standard, text only, 720p. USD.")
    print(f"{credits} credits/take; {pairs} pair(s), {pairs*2} takes, {pairs*2*credits} credits.")
    print("Basis        USD/take    USD/planned takes")
    for name, rate in unit_prices().items():
        print(f"{name:10} {credits*rate:10.4f} {pairs*2*credits*rate:16.4f}")
    print("Max-L values assume all monthly credits are consumed. Checkout tax is excluded.")


def record(args):
    sid = args.take.strip()
    if not sid or len(sid) > 150:
        raise ValueError("take ID must contain 1–150 characters")
    if args.refunded > args.debited:
        raise ValueError("refund cannot exceed the settled debit")
    if args.no_output and args.veto:
        raise ValueError("a veto applies only to a delivered clip")
    marks = args.scores or (None, None, None)
    usable = int(bool(args.scores and min(marks) > 0 and sum(marks) >= 5 and not args.veto))
    row = (sid, date.today().isoformat(), args.case, args.variant, args.quoted, args.debited,
           args.refunded, "no-output" if args.no_output else "delivered", *marks,
           int(args.veto), usable, args.note)
    with sqlite3.connect(args.db) as db:
        db.execute(SCHEMA)
        try:
            db.execute("INSERT INTO takes VALUES (" + ",".join("?" for _ in row) + ")", row)
        except sqlite3.IntegrityError:
            raise ValueError(f"take ID already exists: {sid}")
    print(f"Recorded {sid}. Net credits: {args.debited-args.refunded}. Usable: {bool(usable)}.")


def read_rows(path):
    if not path.exists():
        return []
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        return list(db.execute("SELECT * FROM takes ORDER BY rowid"))


def report(rows, plan):
    if not rows:
        print("No settled takes recorded.")
        return
    rate = unit_prices()[plan]
    groups = defaultdict(list)
    for row in rows:
        for variant in (row["variant"], "all"):
            groups[(row["case_id"], variant)].append(row)
    print(f"USD basis: {plan}; net = debited - refunded; extra = takes after the first per variant.")
    print("case / variant | takes | extra | kept | usable % | net credits | credits/kept | USD/kept")
    for (case, variant), takes in sorted(groups.items()):
        kept = sum(r["usable"] for r in takes)
        extra = len(takes)-len({r["variant"] for r in takes})
        net = sum(r["debited"]-r["refunded"] for r in takes)
        costs = f"{D(net)/kept:.2f} | {net*rate/kept:.4f}" if kept else "n/a | n/a"
        print(f"{case} / {variant} | {len(takes)} | {extra} | {kept} | {kept/len(takes):.1%} | {net} | {costs}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="list the study IDs")
    check = commands.add_parser("check", help="validate the manifest and bilingual cards")
    check.add_argument("--online", action="store_true", help="also check gallery and remote video HEAD responses")
    commands.add_parser("render", help="regenerate the Markdown cards from cases.json")
    estimate = commands.add_parser("budget", help="estimate a balanced A/B shoot")
    estimate.add_argument("case", choices=CARDS)
    estimate.add_argument("--pairs", type=nonnegative, default=1)
    log = commands.add_parser("record", help="record a settled attempt using its actual debit/refund")
    log.add_argument("case", choices=CARDS)
    log.add_argument("variant", choices=("A","B"))
    log.add_argument("--take", required=True, help="unique local ID; omit account and payment details")
    log.add_argument("--quoted", type=nonnegative, help="optional credit quote before generation")
    log.add_argument("--debited", type=nonnegative, required=True)
    log.add_argument("--refunded", type=nonnegative, default=0)
    result = log.add_mutually_exclusive_group(required=True)
    result.add_argument("--scores", type=scores, help="three rubric scores, in card order")
    result.add_argument("--no-output", action="store_true", help="settled attempt with no delivered clip")
    log.add_argument("--veto", action="store_true", help="the card's veto occurred")
    log.add_argument("--note", default="")
    summary = commands.add_parser("summary", help="compute yield, extra attempts and cost per usable shot")
    summary.add_argument("--plan", choices=unit_prices(), default="reference")
    export = commands.add_parser("export", help="write a UTF-8 CSV ledger to stdout")
    for command in (log, summary, export):
        command.add_argument("--db", type=Path, default=Path("takes.sqlite3"))
    args = parser.parse_args()
    if args.command == "list":
        for c in CARDS.values():
            print(c["id"], c["title"]["en"], sep="  ")
    elif args.command == "check":
        verify(args.online)
    elif args.command == "render":
        dest = ROOT / "cards"
        dest.mkdir(exist_ok=True)
        for c in CARDS.values():
            for lang,suffix in (("en", ".md"), ("zh", ".zh.md")):
                (dest / (c["id"] + suffix)).write_text(md_card(c,lang), encoding="utf-8")
    elif args.command == "budget":
        budget(args.case,args.pairs)
    elif args.command == "record":
        record(args)
    elif args.command == "summary":
        report(read_rows(args.db),args.plan)
    elif args.command == "export":
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", newline="")
        writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(dict(r) for r in read_rows(args.db))


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, ValueError, OSError, sqlite3.Error) as exc:
        sys.exit(str(exc) or "Manifest validation failed.")
