from __future__ import annotations

import gzip
import json
import math
import subprocess
from collections import Counter
from decimal import Decimal
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
from schurfer_analytics import ml02_radar as mr
from schurfer_analytics.bybit_compressed_spring import (
    DAY_MS,
    HOUR_MS,
    WINDOW_END_MS,
    Features,
    Series,
)

if TYPE_CHECKING:
    from collections.abc import Callable

T = mr.PILOT_FIRST_MONDAY_MS
START = T - 400 * HOUR_MS


def make_series(
    close: Callable[[int], float] = lambda h: 100.0,
    *,
    first: int = START,
    last: int = T + 20 * DAY_MS,
    turnover: float = 200_000.0,
    oi: float = 1_000.0,
    funding_every_h: int = 8,
    end_ms: int = WINDOW_END_MS - 1,
) -> Series:
    """Hourly bars from ``first`` to ``last`` (exclusive), close as a function of the hour
    index from ``first``; high and low equal the close."""
    series = Series(launch_ms=first, end_ms=end_ms)
    for i, start in enumerate(range(first, last, HOUR_MS)):
        c = close(i)
        series.bars[start] = (c, c, c, turnover)
        series.oi[start] = oi
        if i and i % funding_every_h == 0:
            series.funding[start] = 0.0001
    return series


def inst(symbol: str = "AAAUSDT", **kwargs: object) -> mr.Instrument:
    return mr.Instrument.of(symbol, make_series(**kwargs))  # type: ignore[arg-type]


def test_a_complete_history_is_eligible_with_finite_features() -> None:
    row = mr.eligible_row(inst(), T)
    assert isinstance(row, mr.Row)
    assert len(row.features) == len(mr.FEATURES)
    assert row.turnover24 == 24 * 200_000.0
    assert row.features[mr.FEATURES.index("F16")] == pytest.approx(400 / 24)


def test_pegged_symbols_are_excluded_first() -> None:
    assert mr.eligible_row(inst("USDEUSDT"), T) == "pegged"
    assert mr.eligible_row(inst("USTCUSDT"), T) != "pegged"


def test_age_needs_338_hours_from_the_first_kline() -> None:
    assert mr.eligible_row(inst(first=T - 337 * HOUR_MS), T) == "age"
    assert isinstance(mr.eligible_row(inst(first=T - 338 * HOUR_MS), T), mr.Row)


def test_a_kline_gap_inside_the_lookback_needs_a_fresh_warm_up() -> None:
    gap_inside = make_series()
    del gap_inside.bars[T - 300 * HOUR_MS]
    assert mr.eligible_row(mr.Instrument.of("A", gap_inside), T) == "klines"
    gap_before = make_series()
    del gap_before.bars[T - 338 * HOUR_MS]
    assert isinstance(mr.eligible_row(mr.Instrument.of("A", gap_before), T), mr.Row)


def test_a_bar_ending_after_delivery_is_not_complete() -> None:
    partial = inst(end_ms=T - HOUR_MS + 30 * 60_000)
    assert mr.eligible_row(partial, T) == "klines"


def test_open_interest_needs_the_three_lags_and_80_percent() -> None:
    zero = make_series()
    zero.oi[T - 25 * HOUR_MS] = 0.0
    assert mr.eligible_row(mr.Instrument.of("A", zero), T) == "open_interest"
    sparse = make_series()
    gaps = [k for k in range(2, 338) if k not in mr.OI_LAGS_H]
    for k in gaps[: 337 - mr.OI_MIN_POSITIVE]:
        del sparse.oi[T - k * HOUR_MS]
    assert isinstance(mr.eligible_row(mr.Instrument.of("A", sparse), T), mr.Row)
    del sparse.oi[T - gaps[337 - mr.OI_MIN_POSITIVE] * HOUR_MS]
    assert mr.eligible_row(mr.Instrument.of("A", sparse), T) == "open_interest"


def test_funding_needs_a_recent_settlement_and_short_past_intervals() -> None:
    assert mr.eligible_row(inst(funding_every_h=12), T) == "funding"
    stale = make_series()
    for stamp in [s for s in stale.funding if s >= T - 8 * HOUR_MS]:
        del stale.funding[stamp]
    assert mr.eligible_row(mr.Instrument.of("A", stale), T) == "funding"
    hourly = mr.eligible_row(inst(funding_every_h=1), T)
    assert isinstance(hourly, mr.Row)
    # 0.0001 per hour scaled to 8 hours.
    assert hourly.features[mr.FEATURES.index("F13")] == pytest.approx(0.0008)


def test_liquidity_floor_is_two_million_over_24_hours() -> None:
    assert mr.eligible_row(inst(turnover=80_000.0), T) == "liquidity"
    assert isinstance(mr.eligible_row(inst(turnover=2_000_000 / 24 + 1), T), mr.Row)


def test_label_is_the_end_price_at_least_20_percent_above_p0() -> None:
    def jump(at_h: int, factor: float) -> Callable[[int], float]:
        return lambda i: 100.0 * (factor if i >= at_h else 1.0)

    p1_index = 400 + 72
    assert mr.label(inst(close=jump(p1_index, 1.2)), T).hit is True
    assert mr.label(inst(close=jump(p1_index, 1.19)), T).hit is False
    assert mr.label(inst(close=jump(p1_index + 1, 1.5)), T).hit is False


def test_label_is_unknown_when_an_outcome_bar_is_missing_or_partial() -> None:
    missing = make_series()
    del missing.bars[T + 72 * HOUR_MS]
    assert mr.label(mr.Instrument.of("A", missing), T).hit is None
    delivered = inst(end_ms=T + 72 * HOUR_MS + 30 * 60_000)
    assert mr.label(delivered, T).hit is None


def test_a_flagged_price_stands_unless_its_bar_is_thin() -> None:
    p1 = T + 72 * HOUR_MS
    traded = make_series()
    traded.bars[p1] = (400.0, 400.0, 400.0, 200_000.0)
    lab = mr.label(mr.Instrument.of("A", traded), T)
    assert lab.flagged and lab.hit is True
    thin = make_series()
    thin.bars[p1] = (400.0, 400.0, 400.0, 1_000.0)
    lab = mr.label(mr.Instrument.of("A", thin), T)
    assert lab.flagged and lab.hit is None


def test_a_flagged_price_needs_all_24_earlier_bars_to_stand() -> None:
    p1 = T + 72 * HOUR_MS
    gap = make_series()
    gap.bars[p1] = (400.0, 400.0, 400.0, 200_000.0)
    del gap.bars[p1 - 10 * HOUR_MS]
    lab = mr.label(mr.Instrument.of("A", gap), T)
    assert lab.flagged and lab.hit is None


def test_an_exact_20_percent_move_is_a_hit_in_decimal() -> None:
    # 1.2 * 0.0027 rounds above 0.00324 in binary floating point.
    assert 0.00324 < 1.2 * 0.0027
    assert mr.hit(Decimal("0.0027"), Decimal("0.00324"))
    assert not mr.hit(Decimal("0.0027"), Decimal("0.0032399"))
    assert mr.hit(Decimal(100), Decimal(120))
    # Beyond the 28 digits of the default Decimal context, still exact.
    p0 = Decimal("1.00000000000000000000000000000000001")
    assert mr.hit(p0, Decimal("1.200000000000000000000000000000000012"))
    assert not mr.hit(p0, Decimal("1.200000000000000000000000000000000011"))


def _kline_line(symbol: str, start: int, close: str) -> bytes:
    item = [str(start), close, close, close, close, "1", "1000"]
    response = {"result": {"symbol": symbol, "list": [item]}}
    line = {"kind": "kline_60", "symbol": symbol, "params": {}, "response": response}
    return json.dumps(line).encode() + b"\n"


def test_published_closes_survive_where_the_float_would_not(tmp_path: Path) -> None:
    p0, p1 = "1.000000000000003", "1.2000000000000036"
    assert Decimal(repr(float(p1))) != Decimal(p1)
    path = tmp_path / "snapshot.jsonl.gz"
    with gzip.open(path, "wb") as stream:
        stream.write(_kline_line("A", T, p0))
        stream.write(_kline_line("A", T + 72 * HOUR_MS, p1))
        stream.write(_kline_line("A", T + HOUR_MS, "0.00324"))
    raw = mr.non_round_trip_closes(path)
    assert set(raw["A"]) <= {T, T + 72 * HOUR_MS}
    assert T + 72 * HOUR_MS in raw["A"]
    series = make_series()
    series.bars[T] = (float(p0), float(p0), float(p0), 200_000.0)
    series.bars[T + 72 * HOUR_MS] = (float(p1), float(p1), float(p1), 200_000.0)
    assert mr.label(mr.Instrument.of("A", series, raw["A"]), T).hit is True


def test_ties_go_to_higher_turnover_then_lower_symbol() -> None:
    rows = [
        mr.Row("B", 5.0, (1.0,)),
        mr.Row("A", 5.0, (1.0,)),
        mr.Row("C", 9.0, (1.0,)),
        mr.Row("D", 1.0, (2.0,)),
    ]
    assert mr.top10(rows, 0) == ["D", "C", "A", "B"]


def _universe() -> dict[str, Series]:
    """Ten steady risers (high F1, zero F5, hits), ten oscillators (zero F1, high F5,
    misses) and forty flat instruments."""

    def rise(i: int) -> float:
        return 100.0 * 1.005**i

    def wobble(i: int) -> float:
        return 105.0 if i % 2 else 100.0

    out = {f"R{k:02d}USDT": make_series(rise) for k in range(10)}
    out |= {f"W{k:02d}USDT": make_series(wobble) for k in range(10)}
    out |= {f"F{k:02d}USDT": make_series() for k in range(40)}
    return out


def test_a_day_compares_the_two_top_tens_on_the_same_labels() -> None:
    instruments = [mr.Instrument.of(s, series) for s, series in sorted(_universe().items())]
    reasons: Counter[str] = Counter()
    day = mr.decide_day(instruments, T, reasons)
    assert day.eligible == 60 and day.d == 1.0
    assert day.picks == 20 and day.unknown_picks == 0
    assert not reasons


def test_a_day_below_fifty_eligible_instruments_is_dropped() -> None:
    universe = _universe()
    instruments = [mr.Instrument.of(s, universe[s]) for s in sorted(universe)[:49]]
    assert mr.decide_day(instruments, T, Counter()).d is None


def test_weeks_with_fewer_than_five_days_are_empty_slots() -> None:
    days: dict[int, float | None] = {T + k * DAY_MS: 0.1 for k in range(7)}
    days |= {T + (7 + k) * DAY_MS: 0.2 for k in range(4)}
    days[T + 11 * DAY_MS] = None
    assert mr.weekly_slots(days, T, 2) == [pytest.approx(0.1), None]


def test_newey_west_pairs_only_consecutive_calendar_weeks() -> None:
    slots = [0.1, 0.3, None, 0.2, 0.0]
    pw = mr.power(slots)
    e = [0.1 - 0.15, 0.3 - 0.15, 0.0, 0.2 - 0.15, 0.0 - 0.15]
    gamma0 = sum(v * v for v in e)
    gamma1 = e[0] * e[1] + e[3] * e[4]  # the empty slot breaks the pairs around it
    assert pw.status == mr.ESTIMATED
    assert pw.included == 4 and pw.mean == pytest.approx(0.15)
    assert pw.v_nw == pytest.approx((gamma0 + gamma1) / 16)
    assert pw.k == 1.0  # negative autocovariance is floored
    assert pw.s_w is not None
    expected = ((1.96 + 0.84) * pw.s_w / (1 / 70)) ** 2
    assert pw.required_weeks == pytest.approx(expected)


def test_positive_autocorrelation_inflates_k() -> None:
    pw = mr.power([0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0])
    assert pw.k == pytest.approx(math.sqrt(1.625))


def test_zero_variance_or_too_few_weeks_leave_power_not_estimated() -> None:
    for slots in ([0.0, None, 0.0, 0.0], [0.1, 0.1, 0.1], [0.2, None, None], [None, None]):
        pw = mr.power(slots)
        assert pw.status == mr.NOT_ESTIMATED
        assert pw.required_weeks is None and pw.k is None


REGISTERED_SHA = "4110aea" + "0" * 33
REVIEWED = f"# ML-02\n\nStatus: draft r6.\n\n| Snapshot | {mr.SNAPSHOT_SHA256} |\n"
REGISTERED = REVIEWED.replace(
    "draft r6.\n\n", "draft r6.\n\n**Registered on 2026-12-28 at commit 4110aea.**\n\n"
)
AGREE_GPT = "| 27.12.2026 · регистрация ML4 · GPT `AGREE` | `4110aea` | Протокол принят | - | - |"
AGREE_COLLEAGUE = "| 28.12.2026 · регистрация ML4 · коллега `AGREE` | `4110aea` | Дизайн | - | - |"
APPROVAL = (
    "| 29.12.2026 · пилот B1/B5 · разрешение | `4110aea` | Владелец разрешил "
    f"{mr.PILOT_WINDOW} | - | - |"
)
CARD = "\n".join((AGREE_GPT, AGREE_COLLEAGUE, APPROVAL))
SEEN = f"| 60 | ml02_radar_v1 pilot | {mr.PILOT_WINDOW} | protocol 4110aea |"


class FakeGit:
    def __init__(self, files: dict[str, str], *, dirty: bool = False) -> None:
        self.files = {"HEAD": files, REGISTERED_SHA: {mr.PROTOCOL_PATH: REVIEWED}}
        self._dirty = dirty

    def head(self) -> str:
        return "HEAD"

    def dirty(self) -> bool:
        return self._dirty

    def resolve(self, revision: str) -> str:
        if not REGISTERED_SHA.startswith(revision):
            raise subprocess.CalledProcessError(128, "git")
        return REGISTERED_SHA

    def is_ancestor(self, older: str, newer: str) -> bool:
        return (older, newer) == (REGISTERED_SHA, "HEAD")

    def show(self, revision: str, path: str) -> str:
        return self.files[revision][path]


def _files(**overrides: str) -> dict[str, str]:
    return {
        mr.PROTOCOL_PATH: REGISTERED,
        mr.CARD_PATH: CARD,
        mr.SEEN_WINDOWS_PATH: SEEN,
    } | {getattr(mr, key): value for key, value in overrides.items()}


def test_the_run_gate_ties_the_run_to_the_registered_commit() -> None:
    record = mr.require_run_gate(FakeGit(_files()), mr.SNAPSHOT_SHA256)
    assert record.protocol_commit == REGISTERED_SHA
    assert record.registered_on == "2026-12-28"


def test_the_run_gate_reads_rows_padded_by_prettier() -> None:
    padded = "\n".join(
        row.replace(" | ", "      | ", 1).replace("| ", "|   ", 1) for row in CARD.split("\n")
    )
    assert padded != CARD
    record = mr.require_run_gate(FakeGit(_files(CARD_PATH=padded)), mr.SNAPSHOT_SHA256)
    assert record.protocol_commit == REGISTERED_SHA


def test_the_run_gate_refuses_anything_missing_or_changed() -> None:
    edited = REGISTERED.replace("# ML-02", "# ML-02 edited")
    misplaced = REVIEWED + "\n**Registered on 2026-12-28 at commit 4110aea.**\n"
    cases: list[tuple[FakeGit, str]] = [
        (FakeGit(_files(PROTOCOL_PATH=misplaced)), mr.SNAPSHOT_SHA256),
        (FakeGit(_files(CARD_PATH=CARD.replace(AGREE_GPT, ""))), mr.SNAPSHOT_SHA256),
        (
            FakeGit(
                _files(
                    CARD_PATH=CARD.replace(
                        AGREE_COLLEAGUE, AGREE_COLLEAGUE.replace("28.12", "29.12")
                    )
                )
            ),
            mr.SNAPSHOT_SHA256,
        ),
        (
            FakeGit(
                _files(CARD_PATH=CARD.replace(AGREE_GPT, AGREE_GPT.replace("4110aea", "1234567")))
            ),
            mr.SNAPSHOT_SHA256,
        ),
        (
            FakeGit(_files(SEEN_WINDOWS_PATH=SEEN.replace("4110aea", ""))),
            mr.SNAPSHOT_SHA256,
        ),
        (FakeGit(_files(), dirty=True), mr.SNAPSHOT_SHA256),
        (FakeGit(_files(PROTOCOL_PATH=REVIEWED)), mr.SNAPSHOT_SHA256),
        (FakeGit(_files(PROTOCOL_PATH=edited)), mr.SNAPSHOT_SHA256),
        (
            FakeGit(_files(PROTOCOL_PATH=REGISTERED.replace("4110aea", "9999999"))),
            mr.SNAPSHOT_SHA256,
        ),
        (FakeGit(_files()), "0" * 64),
        *(
            (FakeGit(_files(CARD_PATH=CARD.replace(APPROVAL, bad))), mr.SNAPSHOT_SHA256)
            for bad in (
                APPROVAL.replace("29.12.2026", "27.12.2026"),
                APPROVAL.replace("4110aea", "1234567"),
                APPROVAL.replace(mr.PILOT_WINDOW, "2025"),
                APPROVAL.replace("разрешение", "код"),
            )
        ),
        (FakeGit(_files(SEEN_WINDOWS_PATH="| 60 | ml02_radar_v1 pilot |")), mr.SNAPSHOT_SHA256),
    ]
    for git, sha in cases:
        with pytest.raises(SystemExit):
            mr.require_run_gate(git, sha)


def test_run_pilot_reports_power_and_label_coverage() -> None:
    report = mr.run_pilot(Features(_universe(), ()), first_monday=T, weeks=2)
    assert report["labels"]["non_round_trip_closes"] == 0
    assert report["calendar"]["evaluated_days"] == 14
    assert report["calendar"]["empty_slots"] == []
    assert report["labels"]["picks"] == 14 * 20
    assert report["labels"]["pick_coverage"] == 1.0
    # Every day's D is 1, so the weekly means do not vary: power is not estimated.
    assert report["power"]["status"] == mr.NOT_ESTIMATED
    assert report["power"]["required_weeks"] is None
    assert report["power"]["needs_more_than_w2"] is None
    assert report["printed_only"]["mean_weekly_d"] == 1.0


def test_registering_the_real_protocol_is_one_removable_paragraph() -> None:
    """Holds on the draft and after registration: the draft is the file without its
    registration paragraph, if any, and adding that paragraph is reversible."""
    root = Path(__file__).resolve().parents[3]
    text = (root / mr.PROTOCOL_PATH).read_text(encoding="utf-8")
    assert mr.SNAPSHOT_SHA256 in text
    draft = mr.without_registration(text)[0] if mr.REGISTERED.search(text) else text
    assert not mr.REGISTERED.search(draft)
    first_break = draft.index("\n\n", draft.index("Status:"))
    line = "**Registered on 2026-12-28 at commit 4110aea.**"
    registered = draft[:first_break] + "\n\n" + line + draft[first_break:]
    reviewed, match = mr.without_registration(registered)
    assert reviewed == draft and match.group(2) == "4110aea"
