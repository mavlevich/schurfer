"""ML-02 Radar: the power pilot of B1 against B5 before any model code.

Implements docs/research/ml02-radar-top10-v1.md (draft r4): eligibility at each daily
decision ``t = d 00:00 UTC``, the frozen features F1 to F16, the 72 h label, the top 10 of
the simple rules B1 (24 h return) and B5 (24 h volatility), and the power method on the
weekly means of ``D_d = P@10(B1) - P@10(B5)``.

``pilot`` reads labels, so it is an outcome read. Before it opens the snapshot it checks
the protocol's run gate against Git: a clean tree, the registration paragraph as the only
change since the registered commit, the pinned snapshot hash, and an owner approval row
in the card and a seen-windows row, both naming that commit and the pilot window. It
publishes ``s_w``, ``k``, the required weeks ``n`` (or ``power_not_estimated``), the label
coverage and the unknown-label count; the pair's mean difference is printed but selects
nothing.
"""

from __future__ import annotations

import argparse
import bisect
import datetime as dt
import gzip
import itertools
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final, Protocol

from .bybit_carry_feasibility import publish_once
from .bybit_compressed_spring import (
    DAY_MS,
    HOUR_MS,
    WINDOW_END_MS,
    WINDOW_FIRST_MS,
    Features,
    Series,
    _ms,
    load_features,
)
from .bybit_post_funding_screen import verified

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping, Sequence

VERSION: Final = "ml02_radar_v1"
SNAPSHOT_SHA256: Final = "0c1c44972361221e88e96c49efe6e3f97ede351c6804d588cb279341cc234ee2"
PROTOCOL_PATH: Final = "docs/research/ml02-radar-top10-v1.md"
CARD_PATH: Final = "docs/consilium/schurfer-v3/claude-ml.md"
SEEN_WINDOWS_PATH: Final = "docs/research/seen-windows-registry.md"
REGISTERED: Final = re.compile(
    r"^\*\*Registered on (\d{4}-\d{2}-\d{2}) at commit ([0-9a-f]{7,40})\.\*\*$", re.M
)
# Journal rows of the card, one per record, each naming the registered commit's first
# 7 characters in its second column. Formats are fixed in the card's run-gate section;
# prettier pads table cells, so any run of spaces may precede a column bar.
AGREEMENT_ROW: Final = re.compile(
    r"^\|[ \t]*(\d{2})\.(\d{2})\.(\d{4}) · регистрация ML4 · GPT `AGREE`[ \t]*\|([^|]*)\|.*$",
    re.M,
)
APPROVAL_ROW: Final = re.compile(
    r"^\|[ \t]*(\d{2})\.(\d{2})\.(\d{4}) · пилот B1/B5 · разрешение[ \t]*\|([^|]*)\|.*$",
    re.M,
)
SEEN_MARKER: Final = "ml02_radar_v1 pilot"
PILOT_WINDOW: Final = "2025-02-03..2025-09-21"

PEGGED: Final = frozenset(
    {"USDCUSDT", "FDUSDUSDT", "USD1USDT", "RLUSDUSDT", "USDEUSDT", "XAUTUSDT", "PAXGUSDT"}
)
LOOKBACK_BARS: Final = 337
AGE_HOURS: Final = 338
OI_LAGS_H: Final = (1, 25, 73)
OI_MIN_POSITIVE: Final = math.ceil(0.8 * LOOKBACK_BARS)
FUNDING_RECENT_H: Final = 8
FUNDING_WINDOW_H: Final = 72
FUNDING_MAX_GAP_MS: Final = 8 * HOUR_MS
MIN_TURNOVER_USD: Final = 2_000_000.0
MIN_ELIGIBLE: Final = 50
TOP: Final = 10
HORIZON_H: Final = 72
HIT_FACTOR: Final = Fraction(6, 5)
AGE_CAP_DAYS: Final = 365.0

SUSPICIOUS_RANGE: Final = 3.0
SUSPICIOUS_JUMP: Final = 3.0
THIN_TURNOVER_SHARE: Final = 0.01
THIN_TURNOVER_BARS: Final = 24

PILOT_FIRST_MONDAY_MS: Final = _ms(2025, 2, 3)
PILOT_WEEKS: Final = 33
MIN_WEEK_DAYS: Final = 5
WEEK_DAYS: Final = 7
DELTA: Final = 1 / 70
Z_ALPHA: Final = 1.96
Z_POWER: Final = 0.84
W2_WEEKS: Final = 81

REASONS: Final = (
    "pegged",
    "age",
    "klines",
    "open_interest",
    "funding",
    "liquidity",
    "undefined_feature",
)
FEATURES: Final = tuple(f"F{k}" for k in range(1, 17))
B1: Final = FEATURES.index("F1")
B5: Final = FEATURES.index("F5")


# ---------------------------------------------------------------- inputs at t


@dataclass(frozen=True)
class Instrument:
    """One symbol's snapshot series with the lookups the daily decision needs."""

    symbol: str
    series: Series
    first_kline_ms: int
    funding_times: tuple[int, ...]
    raw_closes: Mapping[int, str] = field(default_factory=dict)

    @classmethod
    def of(
        cls, symbol: str, series: Series, raw_closes: Mapping[int, str] | None = None
    ) -> Instrument:
        first = min(series.bars) if series.bars else 0
        return cls(symbol, series, first, tuple(sorted(series.funding)), raw_closes or {})

    def decimal_close(self, start: int) -> Decimal:
        """The published close of the bar starting at ``start``. ``repr`` of the parsed
        float is the published decimal whenever that round-trips; the snapshot scan keeps
        the published string for every close that does not."""
        raw = self.raw_closes.get(start)
        return Decimal(raw) if raw is not None else Decimal(repr(self.series.bars[start][2]))

    @property
    def left_censored(self) -> bool:
        return self.first_kline_ms == WINDOW_FIRST_MS

    def complete(self, start: int) -> bool:
        """The bar starting at ``start`` is stored and ends by delivery or window end."""
        return start in self.series.bars and start + HOUR_MS <= self.series.end_ms + 1

    def close(self, t: int, k: int) -> float:
        """``c_k``: the close of the bar starting ``t - k h``."""
        return self.series.bars[t - k * HOUR_MS][2]


@dataclass(frozen=True)
class Row:
    symbol: str
    turnover24: float
    features: tuple[float, ...]


def _log_returns(inst: Instrument, t: int, count: int) -> list[float]:
    return [math.log(inst.close(t, k) / inst.close(t, k + 1)) for k in range(1, count + 1)]


def _funding_rates(inst: Instrument, t: int) -> list[float] | None:
    """Rates in ``[t - 72 h, t)`` scaled to 8 h by their own past interval, or None."""
    times = inst.funding_times
    lo = bisect.bisect_left(times, t - FUNDING_WINDOW_H * HOUR_MS)
    hi = bisect.bisect_left(times, t)
    if hi == 0 or times[hi - 1] < t - FUNDING_RECENT_H * HOUR_MS:
        return None
    scaled: list[float] = []
    for i in range(lo, hi):
        interval = times[i] - times[i - 1] if i > 0 else 0
        if (
            i == 0
            or times[i] <= inst.first_kline_ms
            or interval <= 0
            or interval > FUNDING_MAX_GAP_MS
        ):
            return None
        scaled.append(inst.series.funding[times[i]] * (8 * HOUR_MS) / interval)
    return scaled


def eligible_row(inst: Instrument, t: int) -> Row | str:
    """The day's row of features, or the first eligibility rule the instrument fails."""
    if inst.symbol in PEGGED:
        return "pegged"
    if not inst.series.bars or (
        not inst.left_censored and inst.first_kline_ms > t - AGE_HOURS * HOUR_MS
    ):
        return "age"
    if not all(inst.complete(t - k * HOUR_MS) for k in range(1, LOOKBACK_BARS + 1)):
        return "klines"
    oi = inst.series.oi
    if any(oi.get(t - k * HOUR_MS, 0.0) <= 0.0 for k in OI_LAGS_H):
        return "open_interest"
    positive = sum(oi.get(t - k * HOUR_MS, 0.0) > 0.0 for k in range(1, LOOKBACK_BARS + 1))
    if positive < OI_MIN_POSITIVE:
        return "open_interest"
    rates = _funding_rates(inst, t)
    if rates is None:
        return "funding"
    bars = inst.series.bars
    turnover24 = sum(bars[t - k * HOUR_MS][3] for k in range(1, 25))
    if turnover24 < MIN_TURNOVER_USD:
        return "liquidity"
    features = _features(inst, t, turnover24, rates)
    if features is None:
        return "undefined_feature"
    return Row(inst.symbol, turnover24, features)


def _features(
    inst: Instrument, t: int, turnover24: float, rates: Sequence[float]
) -> tuple[float, ...] | None:
    bars = inst.series.bars
    c1 = inst.close(t, 1)
    if c1 <= 0 or any(inst.close(t, k) <= 0 for k in range(2, LOOKBACK_BARS + 1)):
        return None
    oi1, oi25, oi73 = (inst.series.oi[t - k * HOUR_MS] for k in OI_LAGS_H)
    last24 = [bars[t - k * HOUR_MS] for k in range(1, 25)]
    daily = [sum(bars[t - (24 * j + k) * HOUR_MS][3] for k in range(1, 25)) for j in range(1, 14)]
    median_day = statistics.median(daily)
    if median_day <= 0:
        return None
    high14 = max(bars[t - k * HOUR_MS][0] for k in range(1, LOOKBACK_BARS + 1))
    born = min(inst.series.launch_ms or inst.first_kline_ms, inst.first_kline_ms)
    values = (
        math.log(c1 / inst.close(t, 25)),
        math.log(c1 / inst.close(t, 73)),
        math.log(c1 / inst.close(t, 169)),
        math.log(c1 / inst.close(t, 337)),
        statistics.pstdev(_log_returns(inst, t, 24)),
        statistics.pstdev(_log_returns(inst, t, 168)),
        (max(b[0] for b in last24) - min(b[1] for b in last24)) / c1,
        math.log(turnover24),
        turnover24 / median_day,
        math.log(oi1 / oi25),
        math.log(oi1 / oi73),
        oi1 * c1 / turnover24,
        rates[-1],
        statistics.fmean(rates),
        c1 / high14 - 1.0 if high14 > 0 else math.nan,
        min((t - born) / DAY_MS, AGE_CAP_DAYS),
    )
    return values if all(math.isfinite(v) for v in values) else None


# ---------------------------------------------------------------- label


@dataclass(frozen=True)
class Label:
    hit: bool | None  # None: unknown
    flagged: bool


def _suspicious(inst: Instrument, start: int) -> tuple[bool, bool]:
    """(flagged, rejected) for the bar starting at ``start`` under the protocol rule."""
    high, low, close, turnover = inst.series.bars[start]
    previous = inst.series.bars.get(start - HOUR_MS)
    flagged = (low <= 0 or high / low > SUSPICIOUS_RANGE) or (
        previous is not None
        and previous[2] > 0
        and not (1 / SUSPICIOUS_JUMP <= close / previous[2] <= SUSPICIOUS_JUMP)
    )
    if not flagged:
        return False, False
    earlier = [start - k * HOUR_MS for k in range(1, THIN_TURNOVER_BARS + 1)]
    if not all(inst.complete(s) for s in earlier):
        # The flagged price cannot be checked against all 24 earlier bars: unknown.
        return True, True
    median = statistics.median(inst.series.bars[s][3] for s in earlier)
    return True, turnover <= 0 or turnover < THIN_TURNOVER_SHARE * median


def label(inst: Instrument, t: int) -> Label:
    """Hit when the close of ``[t + 72 h, t + 73 h)`` is at least 20% above that of
    ``[t, t + 1 h)``; unknown when either bar is missing, partial or rejected."""
    p0_start, p1_start = t, t + HORIZON_H * HOUR_MS
    if not (inst.complete(p0_start) and inst.complete(p1_start)):
        return Label(None, flagged=False)
    flagged = False
    for start in (p0_start, p1_start):
        is_flagged, rejected = _suspicious(inst, start)
        flagged |= is_flagged
        if rejected:
            return Label(None, flagged=True)
    p0, p1 = inst.decimal_close(p0_start), inst.decimal_close(p1_start)
    if p0 <= 0:
        return Label(None, flagged=flagged)
    return Label(hit(p0, p1), flagged=flagged)


def hit(p0: Decimal, p1: Decimal) -> bool:
    """``P1 >= 1.2 * P0`` on the published prices, exactly: as fractions there is no
    rounding at any precision, unlike a ``Decimal`` product under its context."""
    return Fraction(p1) >= HIT_FACTOR * Fraction(p0)


def non_round_trip_closes(path: Path) -> dict[str, dict[int, str]]:
    """Published kline closes in the window whose float ``repr`` is not the same decimal,
    by symbol and bar start. ``load_features`` keeps floats; these strings restore the
    exact price wherever the float would not."""
    out: dict[str, dict[int, str]] = {}
    with gzip.open(path, "rb") as stream:
        for line_bytes in stream:
            line = json.loads(line_bytes)
            if line["kind"] != "kline_60":
                continue
            for item in line["response"]["result"]["list"]:
                start, close = int(item[0]), str(item[4])
                if WINDOW_FIRST_MS <= start < WINDOW_END_MS and Decimal(close) != Decimal(
                    repr(float(close))
                ):
                    out.setdefault(line["symbol"], {})[start] = close
    return out


# ---------------------------------------------------------------- ranking


def top10(rows: Iterable[Row], feature: int) -> list[str]:
    """Top 10 by descending score; ties to the higher 24 h turnover, then the lower symbol
    in byte order. Ranks within the day keep the raw order, so raw scores sort the same."""
    ordered = sorted(rows, key=lambda r: (-r.features[feature], -r.turnover24, r.symbol.encode()))
    return [r.symbol for r in ordered[:TOP]]


@dataclass(frozen=True)
class Day:
    t: int
    eligible: int
    d: float | None  # None: dropped by the 50-instrument rule
    picks: int
    unknown_picks: int
    flagged_picks: int
    known_eligible: int


def decide_day(instruments: Sequence[Instrument], t: int, reasons: Counter[str]) -> Day:
    rows: list[Row] = []
    for inst in instruments:
        row = eligible_row(inst, t)
        if isinstance(row, str):
            reasons[row] += 1
        else:
            rows.append(row)
    if len(rows) < MIN_ELIGIBLE:
        return Day(t, len(rows), None, 0, 0, 0, 0)
    by_symbol = {inst.symbol: inst for inst in instruments}
    labels = {row.symbol: label(by_symbol[row.symbol], t) for row in rows}
    lists = (top10(rows, B1), top10(rows, B5))
    precision = [sum(labels[s].hit is True for s in picks) / TOP for picks in lists]
    picked = [s for picks in lists for s in picks]
    return Day(
        t,
        len(rows),
        precision[0] - precision[1],
        len(picked),
        sum(labels[s].hit is None for s in picked),
        sum(labels[s].flagged for s in picked),
        sum(lab.hit is not None for lab in labels.values()),
    )


# ---------------------------------------------------------------- inference


def weekly_slots(
    days: Mapping[int, float | None], first_monday: int, weeks: int
) -> list[float | None]:
    """Calendar slots of weekly means: a week with fewer than 5 evaluated days is empty."""
    slots: list[float | None] = []
    for w in range(weeks):
        start = first_monday + w * WEEK_DAYS * DAY_MS
        values = [v for k in range(WEEK_DAYS) if (v := days.get(start + k * DAY_MS)) is not None]
        slots.append(statistics.fmean(values) if len(values) >= MIN_WEEK_DAYS else None)
    return slots


ESTIMATED: Final = "estimated"
NOT_ESTIMATED: Final = "power_not_estimated"


@dataclass(frozen=True)
class Power:
    status: str
    included: int
    mean: float | None
    s_w: float | None
    v_nw: float | None
    k: float | None
    required_weeks: float | None


def power(slots: Sequence[float | None]) -> Power:
    """``s_w``, the lag-1 Newey-West inflation ``k`` over calendar slots (a pair with an
    empty slot adds zero, no wrap) and ``n = ((1.96 + 0.84) * s_w * k / delta)^2``.
    Fewer than 2 included weeks, or equal weekly means (``k`` would be 0 / 0), give
    ``power_not_estimated``, never a span of 0 weeks."""
    values = [x for x in slots if x is not None]
    n = len(values)
    if n < 2:
        mean = values[0] if values else None
        return Power(NOT_ESTIMATED, n, mean, None, None, None, None)
    mean = statistics.fmean(values)
    # statistics.stdev is exact, so equal weekly means give exactly 0 even where the
    # float mean is off by one ulp and the residuals below would not all be 0.
    s_w = statistics.stdev(values)
    if s_w == 0:
        return Power(NOT_ESTIMATED, n, mean, 0.0, None, None, None)
    e = [0.0 if x is None else x - mean for x in slots]
    gamma0 = sum(v * v for v in e)
    gamma1 = sum(a * b for a, b in itertools.pairwise(e))
    v_nw = (gamma0 + gamma1) / n**2
    k = max(1.0, math.sqrt(v_nw / (gamma0 / n**2)))
    required = ((Z_ALPHA + Z_POWER) * s_w * k / DELTA) ** 2
    return Power(ESTIMATED, n, mean, s_w, v_nw, k, required)


# ---------------------------------------------------------------- pilot


class Git(Protocol):
    def head(self) -> str: ...
    def dirty(self) -> bool: ...
    def resolve(self, revision: str) -> str: ...
    def is_ancestor(self, older: str, newer: str) -> bool: ...
    def show(self, revision: str, path: str) -> str: ...


class RealGit:
    """Read-only git queries in the repository that holds the current directory."""

    def __init__(self) -> None:
        executable = shutil.which("git")
        if executable is None:
            raise SystemExit("git executable is unavailable")
        self._git = executable

    def _run(self, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
        return subprocess.run(  # noqa: S603 -- resolved git binary, fixed argv
            [self._git, *args], capture_output=True, text=True, check=check
        )

    def head(self) -> str:
        return self._run("rev-parse", "HEAD").stdout.strip()

    def dirty(self) -> bool:
        return bool(self._run("status", "--porcelain").stdout.strip())

    def resolve(self, revision: str) -> str:
        return self._run("rev-parse", "--verify", f"{revision}^{{commit}}").stdout.strip()

    def is_ancestor(self, older: str, newer: str) -> bool:
        return self._run("merge-base", "--is-ancestor", older, newer, check=False).returncode == 0

    def show(self, revision: str, path: str) -> str:
        return self._run("show", f"{revision}:{path}").stdout


@dataclass(frozen=True)
class RunRecord:
    head: str
    protocol_commit: str
    registered_on: str


def without_registration(text: str) -> tuple[str, re.Match[str]]:
    """The protocol text with its registration paragraph removed, and the match. The line
    must occur once and be the whole paragraph directly below the status paragraph."""
    matches = list(REGISTERED.finditer(text))
    if len(matches) != 1:
        raise SystemExit("the ML-02 protocol is not registered; the pilot reads labels")
    paragraphs = text.split("\n\n")
    status = next((i for i, para in enumerate(paragraphs) if para.startswith("Status:")), None)
    if status is None or status + 1 >= len(paragraphs):
        raise SystemExit("the ML-02 protocol has no status paragraph")
    if paragraphs[status + 1] != matches[0].group(0):
        raise SystemExit("the registration is not its own paragraph below the status")
    del paragraphs[status + 1]
    return "\n\n".join(paragraphs), matches[0]


def _row_date(row: re.Match[str]) -> dt.date:
    return dt.date(int(row.group(3)), int(row.group(2)), int(row.group(1)))


def require_run_gate(git: Git, features_sha256: str) -> RunRecord:
    """The protocol's run gate, checked against Git before the snapshot is opened."""
    if git.dirty():
        raise SystemExit("the pilot runs only from a clean working tree")
    head = git.head()
    protocol = git.show(head, PROTOCOL_PATH)
    reviewed, registration = without_registration(protocol)
    try:
        commit = git.resolve(registration.group(2))
    except subprocess.CalledProcessError as error:
        raise SystemExit("the registered commit does not exist") from error
    if not git.is_ancestor(commit, head):
        raise SystemExit("the registered commit is not an ancestor of HEAD")
    if git.show(commit, PROTOCOL_PATH) != reviewed:
        raise SystemExit("the protocol changed since the registered commit beyond registration")
    if features_sha256 != SNAPSHOT_SHA256 or SNAPSHOT_SHA256 not in protocol:
        raise SystemExit("the snapshot hash is not the one the protocol pins")
    registered_on = dt.date.fromisoformat(registration.group(1))
    short = commit[:7]
    card = git.show(head, CARD_PATH)
    # GPT is both the reviewer and the colleague the card names: one agreement row.
    agreed = any(
        _row_date(row) <= registered_on and short in row.group(4)
        for row in AGREEMENT_ROW.finditer(card)
    )
    if not agreed:
        raise SystemExit(f"the card lacks GPT's AGREE on {short} dated by registration")
    approved = any(
        _row_date(row) >= registered_on and short in row.group(4) and PILOT_WINDOW in row.group(0)
        for row in APPROVAL_ROW.finditer(card)
    )
    if not approved:
        raise SystemExit(
            f"no owner approval row for the pilot naming {short} and {PILOT_WINDOW}, "
            "dated on or after registration"
        )
    seen = git.show(head, SEEN_WINDOWS_PATH).split("\n")
    if not any(SEEN_MARKER in line and PILOT_WINDOW in line and short in line for line in seen):
        raise SystemExit(f"no seen-windows row naming {SEEN_MARKER!r}, {PILOT_WINDOW} and {short}")
    return RunRecord(head, commit, registered_on.isoformat())


def run_pilot(
    features: Features,
    raw_closes: Mapping[str, Mapping[int, str]] | None = None,
    first_monday: int = PILOT_FIRST_MONDAY_MS,
    weeks: int = PILOT_WEEKS,
) -> dict[str, Any]:
    raw = raw_closes or {}
    instruments = [
        Instrument.of(symbol, series, raw.get(symbol))
        for symbol, series in sorted(features.instruments.items())
    ]
    reasons: Counter[str] = Counter()
    results = [
        decide_day(instruments, first_monday + i * DAY_MS, reasons)
        for i in range(weeks * WEEK_DAYS)
    ]
    slots = weekly_slots({day.t: day.d for day in results}, first_monday, weeks)
    pw = power(slots)
    evaluated = [day for day in results if day.d is not None]
    picks = sum(day.picks for day in evaluated)
    unknown = sum(day.unknown_picks for day in evaluated)
    eligible = sum(day.eligible for day in evaluated)
    return {
        "version": VERSION,
        "comparison": "B1 minus B5, base case (unknown label = miss)",
        "calendar": {
            "first_monday_ms": first_monday,
            "weeks": weeks,
            "included_weeks": pw.included,
            "empty_slots": [i for i, x in enumerate(slots) if x is None],
            "decision_days": len(results),
            "evaluated_days": len(evaluated),
            "dropped_days": len(results) - len(evaluated),
        },
        "eligibility_exclusions": {reason: reasons[reason] for reason in REASONS},
        "labels": {
            "picks": picks,
            "unknown_picks": unknown,
            "flagged_picks": sum(day.flagged_picks for day in evaluated),
            "non_round_trip_closes": sum(len(v) for v in raw.values()),
            "pick_coverage": (picks - unknown) / picks if picks else None,
            "eligible_rows": eligible,
            "eligible_coverage": (
                sum(day.known_eligible for day in evaluated) / eligible if eligible else None
            ),
        },
        "power": {
            "status": pw.status,
            "s_w": pw.s_w,
            "k": pw.k,
            "v_nw": pw.v_nw,
            "delta": DELTA,
            "required_weeks": pw.required_weeks,
            "w2_weeks": W2_WEEKS,
            "needs_more_than_w2": (
                pw.required_weeks > W2_WEEKS if pw.required_weeks is not None else None
            ),
        },
        "printed_only": {"mean_weekly_d": pw.mean},
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    pilot = sub.add_parser("pilot", help="power pilot B1 against B5 (reads labels)")
    pilot.add_argument("--features", type=Path, required=True)
    pilot.add_argument("--features-sha256", required=True)
    pilot.add_argument("--output-dir", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    record = require_run_gate(RealGit(), args.features_sha256)
    path = verified(args.features, args.features_sha256)
    report = run_pilot(load_features(path), non_round_trip_closes(path)) | {
        "features_sha256": args.features_sha256,
        "code_revision": record.head,
        "working_tree_dirty": False,
        "protocol_commit": record.protocol_commit,
        "registered_on": record.registered_on,
    }
    digest = publish_once(args.output_dir / "pilot.json", report)
    power_part = report["power"]
    sys.stdout.write(
        f"{power_part['status']}: s_w {power_part['s_w']} k {power_part['k']} "
        f"n {power_part['required_weeks']} weeks (W2 {W2_WEEKS}); pilot sha256 {digest}\n"
    )
