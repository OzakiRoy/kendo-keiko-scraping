from __future__ import annotations

import datetime as dt
import re
import sys
from typing import Optional

from kendo_keiko.models import Organization, RawScrapedEvent
from kendo_keiko.scrapers.common import JST, fetch, html_to_text


WEEKDAYS_JA = ["月", "火", "水", "木", "金", "土", "日"]
SCHEDULE_HEADING_RE = re.compile(r"【日\s*程】")
SCHEDULE_END = "【剣道愛好家の皆様】"
SCHEDULE_LINE_RE = re.compile(
    r"(?P<year>20\d{2})年\s*(?P<month>\d{1,2})月\s*"
    r"(?P<day>\d{1,2})日(?P<status>（終了）)?"
    r"(?P<tail>(?:\s*[・･]\s*\d{1,2}日(?:（終了）)?)+)?"
)
TIME_RE = re.compile(
    r"午前\s*(?P<start_hour>\d{1,2})時(?P<start_minute>\d{2})分"
    r"\s*[～〜~]\s*"
    r"(?P<end_hour>\d{1,2})時(?P<end_minute>\d{2})分"
)


def _debug_print(enabled: bool, message: str) -> None:
    if enabled:
        print(f"[DEBUG] {message}", file=sys.stderr)


def _schedule_text(text: str) -> str:
    heading = SCHEDULE_HEADING_RE.search(text)
    if heading is None:
        raise ValueError("千葉剣桜会の稽古予定表が見つかりません")
    start = heading.start()

    end = text.find(SCHEDULE_END, heading.end())
    return text[start:] if end < 0 else text[start:end]


def _parse_schedule_dates(schedule_text: str) -> list[tuple[str, bool]]:
    dates: list[tuple[str, bool]] = []
    for match in SCHEDULE_LINE_RE.finditer(schedule_text):
        year = int(match.group("year"))
        month = int(match.group("month"))
        dates.append(
            (
                dt.date(year, month, int(match.group("day"))).isoformat(),
                match.group("status") is not None,
            )
        )
        tail = match.group("tail") or ""
        for tail_match in re.finditer(
            r"[・･]\s*(?P<day>\d{1,2})日(?P<status>（終了）)?",
            tail,
        ):
            dates.append(
                (
                    dt.date(year, month, int(tail_match.group("day"))).isoformat(),
                    tail_match.group("status") is not None,
                )
            )
    return dates


def _label_value(lines: list[str], label: str) -> Optional[str]:
    normalized_label = re.sub(r"\s+", "", label.strip("【】"))
    for index, line in enumerate(lines):
        current_label = re.sub(r"[【】\s]+", "", line)
        if current_label == normalized_label and index + 1 < len(lines):
            value = lines[index + 1].strip()
            if value and not value.startswith("【"):
                return value
    return None


def parse_chibakenoukai_html(
    *,
    html: str,
    organization: Organization,
    source_url: str,
) -> list[RawScrapedEvent]:
    text = html_to_text(html)
    schedule_text = _schedule_text(text)
    schedule_dates = _parse_schedule_dates(schedule_text)
    if not schedule_dates:
        raise ValueError("千葉剣桜会の稽古予定表に日付がありません")

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    time_match = TIME_RE.search(text)
    if not time_match:
        raise ValueError("千葉剣桜会の稽古時間が見つかりません")

    start_time = (
        f"{int(time_match.group('start_hour')):02d}:"
        f"{time_match.group('start_minute')}"
    )
    end_time = (
        f"{int(time_match.group('end_hour')):02d}:"
        f"{time_match.group('end_minute')}"
    )
    venue = _label_value(lines, "【場　所】")
    if not venue:
        raise ValueError("千葉剣桜会の稽古場所が見つかりません")

    note = (
        "参加費: 不要（体育館使用料無償のため）\n"
        "対象: 大人から始めた剣士、また始めたい剣士、リバ剣\n"
        "申込不要\n"
        "見学のみも大歓迎\n"
        "会員制ではない為、登録手続きはありません"
    )
    events: list[RawScrapedEvent] = []
    for event_date, ended in schedule_dates:
        if ended:
            continue
        event_day = dt.date.fromisoformat(event_date)
        events.append(
            RawScrapedEvent(
                group=organization.name,
                title="ビギナーズ稽古会",
                date=event_date,
                weekday=WEEKDAYS_JA[event_day.weekday()],
                start_time=start_time,
                end_time=end_time,
                venue=venue,
                area=organization.area,
                access=None,
                note=note,
                source_url=source_url,
                event_type=organization.event_type,
                participation_type="anyone",
            )
        )
    return events


def scrape(
    organization: Organization,
    debug: bool = False,
) -> list[RawScrapedEvent]:
    raw_html = fetch(organization.website_url)
    events = parse_chibakenoukai_html(
        html=raw_html,
        organization=organization,
        source_url=organization.website_url,
    )
    _debug_print(debug, f"千葉剣桜会 parsed events: {len(events)}")
    return events
