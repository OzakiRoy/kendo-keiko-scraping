from __future__ import annotations

import hashlib
import json
from datetime import date, timedelta
from pathlib import Path
import unittest

from kendo_keiko.manual_events import (
    DEFAULT_MANUAL_EVENTS_PATH,
    load_manual_events,
    sort_manual_events,
)
from kendo_keiko.listing import select_events
from kendo_keiko.repository import find_organization, load_organizations


class ManualEventDataTests(unittest.TestCase):
    def test_manual_events_file_uses_canonical_order(self) -> None:
        payload = json.loads(
            DEFAULT_MANUAL_EVENTS_PATH.read_text(encoding="utf-8")
        )
        events = payload["events"]

        self.assertEqual(
            [event["event_id"] for event in sort_manual_events(events)],
            [event["event_id"] for event in events],
        )

    def test_cikubujima_keicokai_events_are_valid(self) -> None:
        organizations = load_organizations()
        organization = find_organization(
            organizations,
            "cikubujima_keicokai",
        )
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "cikubujima_keicokai"
        ]
        expected_dates = [
            "2026-09-12",
            "2026-09-19",
            "2026-09-26",
            "2026-10-03",
            "2026-10-10",
            "2026-10-17",
            "2026-10-24",
            "2026-10-31",
            "2026-11-07",
            "2026-11-14",
            "2026-11-21",
            "2026-11-28",
            "2026-12-05",
            "2026-12-12",
            "2026-12-19",
            "2026-12-26",
            "2027-01-09",
            "2027-01-16",
            "2027-01-23",
            "2027-01-30",
            "2027-02-06",
            "2027-02-13",
            "2027-02-20",
            "2027-02-27",
            "2027-03-06",
            "2027-03-13",
            "2027-03-20",
            "2027-03-27",
        ]

        self.assertEqual("竹生島稽古会（剣道稽古会）", organization.name)
        self.assertEqual("滋賀県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/cikubujimakeicokai/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual(
            "registration_required",
            organization.default_participation_type,
        )
        self.assertTrue(organization.default_application_required)

        self.assertEqual(28, len(events))
        self.assertEqual(expected_dates, [event["event_date"] for event in events])

        for event in events:
            self.assertEqual(
                "竹生島稽古会（剣道稽古会）",
                event["organization_name"],
            )
            self.assertEqual(
                "竹生島稽古会（剣道稽古会）",
                event["title"],
            )
            self.assertEqual("土", event["weekday"])
            self.assertEqual("09:00", event["start_time"])
            self.assertEqual("12:00", event["end_time"])
            self.assertEqual("滋賀県", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual(
                "大人300円／中学生まで200円",
                event["fee"],
            )
            self.assertTrue(event["application_required"])
            self.assertEqual(
                "registration_required",
                event["participation_type"],
            )
            self.assertEqual(
                "https://www.instagram.com/cikubujimakeicokai/",
                event["source_url"],
            )
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            self.assertEqual(
                (
                    date.fromisoformat(event["event_date"])
                    - timedelta(days=1)
                ).isoformat(),
                event["review_due_at"],
            )
            self.assertIn("事前登録が必要", event["raw_note"])
            self.assertIn("InstagramのDM", event["raw_note"])
            self.assertIn("グループLINE", event["raw_note"])
            self.assertIn("入会金・年会費なし", event["raw_note"])

        legacy_takashima_events = events[:12]
        self.assertEqual(12, len(legacy_takashima_events))
        for event in legacy_takashima_events:
            self.assertEqual(
                "滋賀県高島市内（詳細は事前登録後に案内）",
                event["venue"],
            )

        december_events = events[12:16]
        self.assertEqual(4, len(december_events))
        self.assertEqual(
            [
                "2026-12-05",
                "2026-12-12",
                "2026-12-19",
                "2026-12-26",
            ],
            [event["event_date"] for event in december_events],
        )
        self.assertEqual(
            [
                "安曇川総合体育館　格技室",
                "草津市総合体育館　剣道場",
                "草津市総合体育館　剣道場",
                "草津市総合体育館　剣道場",
            ],
            [event["venue"] for event in december_events],
        )
        for event in december_events:
            self.assertIn("12月の会場変更", event["raw_note"])

        january_events = events[16:20]
        self.assertEqual(4, len(january_events))
        self.assertEqual(
            [
                "2027-01-09",
                "2027-01-16",
                "2027-01-23",
                "2027-01-30",
            ],
            [event["event_date"] for event in january_events],
        )
        for event in january_events:
            self.assertEqual(
                "草津市総合体育館　剣道場",
                event["venue"],
            )

        february_events = events[20:24]
        self.assertEqual(4, len(february_events))
        self.assertEqual(
            [
                "2027-02-06",
                "2027-02-13",
                "2027-02-20",
                "2027-02-27",
            ],
            [event["event_date"] for event in february_events],
        )
        for event in february_events:
            self.assertEqual(
                "草津市総合体育館　剣道場",
                event["venue"],
            )

        march_events = events[24:]
        self.assertEqual(4, len(march_events))
        self.assertEqual(
            [
                "2027-03-06",
                "2027-03-13",
                "2027-03-20",
                "2027-03-27",
            ],
            [event["event_date"] for event in march_events],
        )
        self.assertEqual(
            [
                "草津市総合体育館　剣道場",
                "草津市総合体育館　剣道場",
                "草津市総合体育館　剣道場",
                "高島B&G　第2体育館",
            ],
            [event["venue"] for event in march_events],
        )
        for event in march_events:
            self.assertIn("2027年3月の予定", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>竹生島稽古会（剣道稽古会）</h3>", index_html)

    def test_bochibochikai_open_keiko_has_official_details(self) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "bochibochikai")
        self.assertEqual("ぼちぼち会", organization.name)
        self.assertEqual("茨城県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/bochibochikai_/",
            organization.website_url,
        )
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual(
            "contact_required",
            organization.default_participation_type,
        )
        self.assertTrue(organization.default_application_required)

        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "bochibochikai"
        ]
        self.assertEqual(4, len(events))
        event = next(
            event
            for event in events
            if event["event_date"] == "2026-11-21"
        )
        self.assertEqual("ぼちぼち会 オープン稽古会", event["title"])
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual("2026-11-21", event["event_date"])
        self.assertEqual("土", event["weekday"])
        self.assertEqual("13:00", event["start_time"])
        self.assertEqual("15:00", event["end_time"])
        self.assertEqual(
            "ゴコーふれあいスポーツセンター サブアリーナ",
            event["venue"],
        )
        self.assertEqual("茨城県", event["area"])
        self.assertEqual("茨城県古河市仁連2042-1", event["address"])
        self.assertEqual("1人100円", event["fee"])
        self.assertTrue(event["application_required"])
        self.assertEqual("contact_required", event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DfECtAxT626/",
            event["source_url"],
        )
        self.assertEqual(
            "bochibochikai-20261121-1300-f65bd7e2",
            event["event_id"],
        )
        self.assertEqual(
            "2026-11-21#13:00#bochibochikai#bochibochikai-20261121-1300-f65bd7e2",
            event["gsi1_sk"],
        )
        self.assertEqual("2026-11-20", event["review_due_at"])
        self.assertIn("経験・年齢・所属", event["raw_note"])
        self.assertIn("DM", event["raw_note"])
        self.assertIn("13:00〜15:00", event["raw_note"])
        self.assertIn("仁連2042-1", event["raw_note"])
        self.assertNotIn("時刻・会場・料金の記載を確認できない", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>ぼちぼち会</h3>", index_html)

    def test_bochibochikai_january_schedule_from_official_post(self) -> None:
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "bochibochikai"
            and event["event_date"].startswith("2027-01-")
        ]
        self.assertEqual(3, len(events))
        self.assertEqual(
            ["2027-01-13", "2027-01-20", "2027-01-27"],
            [event["event_date"] for event in events],
        )
        for event in events:
            self.assertEqual("ぼちぼち会 オープン稽古会", event["title"])
            self.assertEqual("水", event["weekday"])
            self.assertEqual("19:30", event["start_time"])
            self.assertEqual("21:30", event["end_time"])
            self.assertIsNone(event["venue"])
            self.assertEqual("茨城県", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertIsNone(event["fee"])
            self.assertTrue(event["application_required"])
            self.assertEqual("contact_required", event["participation_type"])
            self.assertEqual(
                "https://www.instagram.com/p/Dg86U1nzb_e/",
                event["source_url"],
            )
            self.assertEqual("2027-01-12", event["review_due_at"])
            self.assertIn("一般のみの受付", event["raw_note"])
            self.assertIn("会場・住所・アクセス・料金", event["raw_note"])

    def test_kenen_events_are_valid_and_linked_to_organization(self) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "kenen")
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "kenen"
        ]

        self.assertEqual("剣縁", organization.name)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual(4, len(events))
        self.assertEqual(
            [
                "kenen-20260830-0930-fcace356",
                "kenen-20260922-1330-4099ce0f",
                "kenen-20261115-1530-71aaba0b",
                "kenen-20270117-0930-966989dd",
            ],
            [event["event_id"] for event in events],
        )

        event = events[1]
        self.assertEqual("剣縁", event["organization_name"])
        self.assertEqual("剣縁の集い 第2回", event["title"])
        self.assertEqual("2026-09-22", event["event_date"])
        self.assertEqual("火", event["weekday"])
        self.assertEqual("13:30", event["start_time"])
        self.assertEqual("14:30", event["end_time"])
        self.assertEqual(
            "渋谷区スポーツセンター 第1武道場",
            event["venue"],
        )
        self.assertEqual("東京都", event["area"])
        self.assertEqual("東京都渋谷区西原1-40-18", event["address"])
        self.assertEqual(
            "京王新線「幡ヶ谷駅」南口から徒歩約6分、"
            "小田急線「代々木上原駅」から徒歩約15分",
            event["access"],
        )
        self.assertEqual(
            "1,000円（税込）／名、剣縁法人・個人会員は無料",
            event["fee"],
        )
        self.assertTrue(event["application_required"])
        self.assertEqual(
            "registration_required",
            event["participation_type"],
        )
        self.assertEqual(
            "https://kenen.jp/event/ken-en-no-tsudoi-2",
            event["source_url"],
        )
        self.assertEqual("official_site", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-09-15", event["review_due_at"])
        self.assertIn("終了時刻は予定", event["raw_note"])
        self.assertIn("エントリー締切は2026年9月14日", event["raw_note"])
        self.assertIn("最少催行人数5名", event["raw_note"])
        self.assertIn(
            "https://forms.gle/5McZ8QVgjh961haJ6",
            event["raw_note"],
        )

        event = events[2]
        self.assertEqual("剣縁の集い 第4回", event["title"])
        self.assertEqual("2026-11-15", event["event_date"])
        self.assertEqual("日", event["weekday"])
        self.assertEqual("15:30", event["start_time"])
        self.assertEqual("16:30", event["end_time"])
        self.assertEqual(
            "東京・渋谷区スポーツセンター 第1武道場",
            event["venue"],
        )
        self.assertEqual("東京都", event["area"])
        self.assertTrue(event["application_required"])
        self.assertEqual("registration_required", event["participation_type"])
        self.assertEqual(
            "https://kenen.jp/event/ken-en-no-tsudoi-4",
            event["source_url"],
        )

        event = events[3]
        self.assertEqual("剣縁の集い 第6回", event["title"])
        self.assertEqual("2027-01-17", event["event_date"])
        self.assertEqual("日", event["weekday"])
        self.assertEqual("09:30", event["start_time"])
        self.assertEqual("10:30", event["end_time"])
        self.assertEqual(
            "東京・渋谷区スポーツセンター 第1武道場",
            event["venue"],
        )
        self.assertEqual("東京都", event["area"])
        self.assertEqual("東京都渋谷区西原1-40-18", event["address"])
        self.assertEqual(
            "京王新線「幡ヶ谷駅」南口から徒歩約6分、"
            "小田急線「代々木上原駅」から徒歩約15分",
            event["access"],
        )
        self.assertEqual(
            "1,000円（税込）／名、剣縁法人・個人会員は無料",
            event["fee"],
        )
        self.assertTrue(event["application_required"])
        self.assertEqual("registration_required", event["participation_type"])
        self.assertEqual(
            "https://kenen.jp/event/ken-en-no-tsudoi-6",
            event["source_url"],
        )
        self.assertEqual("2027-01-06", event["review_due_at"])
        self.assertIn("終了時刻は予定", event["raw_note"])
        self.assertIn("申込締切は2027年1月7日（木）17:00", event["raw_note"])
        self.assertIn("最少催行人数5名", event["raw_note"])
        self.assertIn(
            "https://forms.gle/u51vfhZbZ81fRsiF9",
            event["raw_note"],
        )

    def test_magokorokai_events_are_valid_and_linked_to_organization(self) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "magokorokai")
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "magokorokai"
        ]

        self.assertEqual("眞心会", organization.name)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual(44, len(events))
        self.assertEqual(
            [
                "2026-07-28",
                "2026-07-30",
                "2026-08-04",
                "2026-08-18",
                "2026-08-20",
                "2026-08-25",
                "2026-08-27",
                "2026-09-01",
                "2026-09-08",
                "2026-09-10",
                "2026-09-15",
                "2026-09-17",
                "2026-09-24",
                "2026-09-29",
                "2026-10-06",
                "2026-10-08",
                "2026-10-13",
                "2026-10-15",
                "2026-10-20",
                "2026-10-22",
                "2026-10-27",
                "2026-10-29",
                "2026-11-05",
                "2026-11-10",
                "2026-11-12",
                "2026-11-17",
                "2026-11-19",
                "2026-11-24",
                "2026-11-26",
                "2026-12-01",
                "2026-12-08",
                "2026-12-10",
                "2026-12-15",
                "2026-12-17",
                "2026-12-22",
                "2026-12-24",
                "2027-01-05",
                "2027-01-07",
                "2027-01-12",
                "2027-01-14",
                "2027-01-19",
                "2027-01-21",
                "2027-01-26",
                "2027-01-28",
            ],
            [event["event_date"] for event in events],
        )

        october_events = [
            event
            for event in events
            if event["event_date"].startswith("2026-10-")
        ]
        self.assertEqual(8, len(october_events))
        self.assertNotIn(
            "2026-10-01",
            [event["event_date"] for event in october_events],
        )
        self.assertNotIn(
            "2026-10-03",
            [event["event_date"] for event in october_events],
        )
        for event in october_events:
            event_date = date.fromisoformat(event["event_date"])
            self.assertEqual("眞心会 通常稽古", event["title"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("active", event["status"])
            self.assertEqual("19:30", event["start_time"])
            self.assertEqual("20:30", event["end_time"])
            self.assertEqual(
                "春里中学校屋内体育館1階武道場",
                event["venue"],
            )
            self.assertEqual(
                "埼玉県さいたま市見沼区小深作268-19",
                event["address"],
            )
            self.assertEqual(
                "駐車場あり（正門・北門・西門の3か所）",
                event["access"],
            )
            self.assertEqual("会費不要", event["fee"])
            self.assertEqual(
                (event_date - timedelta(days=1)).isoformat(),
                event["review_due_at"],
            )

        november_events = [
            event
            for event in events
            if event["event_date"].startswith("2026-11-")
        ]
        self.assertEqual(7, len(november_events))
        self.assertEqual(
            [
                "2026-11-05",
                "2026-11-10",
                "2026-11-12",
                "2026-11-17",
                "2026-11-19",
                "2026-11-24",
                "2026-11-26",
            ],
            [event["event_date"] for event in november_events],
        )
        for event in november_events:
            event_date = date.fromisoformat(event["event_date"])
            self.assertEqual("眞心会 通常稽古", event["title"])
            self.assertEqual(
                "木" if event_date.weekday() == 3 else "火",
                event["weekday"],
            )
            self.assertEqual(
                "https://magokorokai.crayonsite.com/",
                event["source_url"],
            )
            self.assertEqual("official_site", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("active", event["status"])
            self.assertEqual("19:30", event["start_time"])
            self.assertEqual("20:30", event["end_time"])
            self.assertEqual(
                "春里中学校屋内体育館1階武道場",
                event["venue"],
            )
            self.assertEqual(
                "埼玉県さいたま市見沼区小深作268-19",
                event["address"],
            )
            self.assertEqual(
                "駐車場あり（正門・北門・西門の3か所）",
                event["access"],
            )
            self.assertEqual("会費不要", event["fee"])
            self.assertEqual(
                (event_date - timedelta(days=1)).isoformat(),
                event["review_due_at"],
            )

        december_events = [
            event
            for event in events
            if event["event_date"].startswith("2026-12-")
        ]
        self.assertEqual(7, len(december_events))
        self.assertEqual(
            [
                "2026-12-01",
                "2026-12-08",
                "2026-12-10",
                "2026-12-15",
                "2026-12-17",
                "2026-12-22",
                "2026-12-24",
            ],
            [event["event_date"] for event in december_events],
        )
        for event in december_events:
            event_date = date.fromisoformat(event["event_date"])
            self.assertEqual("眞心会 通常稽古", event["title"])
            self.assertEqual(
                "火" if event_date.weekday() == 1 else "木",
                event["weekday"],
            )
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("active", event["status"])
            self.assertEqual("19:30", event["start_time"])
            self.assertEqual("20:30", event["end_time"])
            self.assertEqual(
                "春里中学校屋内体育館1階武道場",
                event["venue"],
            )
            self.assertEqual("埼玉県", event["area"])
            self.assertEqual(
                "埼玉県さいたま市見沼区小深作268-19",
                event["address"],
            )
            self.assertEqual(
                "駐車場あり（正門・北門・西門）",
                event["access"],
            )
            self.assertEqual("会費不要", event["fee"])
            self.assertEqual(
                "https://magokorokai.crayonsite.com/",
                event["source_url"],
            )
            self.assertEqual("official_site", event["source_type"])
            self.assertEqual(
                "2026-12-01T09:46:04+09:00",
                event["verified_at"],
            )
            expected_review_due = (
                "2026-12-01"
                if event_date == date(2026, 12, 1)
                else (event_date - timedelta(days=1)).isoformat()
            )
            self.assertEqual(expected_review_due, event["review_due_at"])
            self.assertIn("2026年12月カレンダー", event["raw_note"])

        january_events = [
            event
            for event in events
            if event["event_date"].startswith("2027-01-")
            and event["status"] == "active"
        ]
        self.assertEqual(6, len(january_events))
        self.assertEqual(
            [
                "2027-01-05",
                "2027-01-07",
                "2027-01-19",
                "2027-01-21",
                "2027-01-26",
                "2027-01-28",
            ],
            [event["event_date"] for event in january_events],
        )
        for event in january_events:
            event_date = date.fromisoformat(event["event_date"])
            self.assertEqual("眞心会 通常稽古", event["title"])
            self.assertEqual(
                "火" if event_date.weekday() == 1 else "木",
                event["weekday"],
            )
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("active", event["status"])
            self.assertEqual("19:30", event["start_time"])
            self.assertEqual("20:30", event["end_time"])
            self.assertEqual(
                "春里中学校屋内体育館1階武道場",
                event["venue"],
            )
            self.assertEqual("埼玉県", event["area"])
            self.assertEqual(
                "埼玉県さいたま市見沼区小深作268-19",
                event["address"],
            )
            self.assertEqual(
                "駐車場あり（正門・北門・西門の3か所）",
                event["access"],
            )
            self.assertEqual("会費不要", event["fee"])
            self.assertEqual(
                "https://magokorokai.crayonsite.com/",
                event["source_url"],
            )
            self.assertEqual("official_site", event["source_type"])
            self.assertEqual(
                "2026-12-16T12:14:24+09:00",
                event["verified_at"],
            )
            self.assertEqual("2027-01-04", event["review_due_at"])
            self.assertIn("2027年1月カレンダー", event["raw_note"])

        archived_january_events = [
            event
            for event in events
            if event["event_date"] in {"2027-01-12", "2027-01-14"}
        ]
        self.assertEqual(2, len(archived_january_events))
        self.assertTrue(
            all(event["status"] == "archived" for event in archived_january_events)
        )

        existing_events = [
            event for event in events if event["event_date"] < "2026-10-01"
        ]
        existing_digest = hashlib.sha256(
            json.dumps(
                existing_events,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
        self.assertEqual(14, len(existing_events))
        self.assertEqual(
            "e0c6f07b4db52bc7d2beb39b3b2aae8cfbeaac6954b0e9a4b6e11d115437a294",
            existing_digest,
        )
        self.assertEqual(
            len(events),
            len({event["event_id"] for event in events}),
        )

    def test_hagakurey_weeknight_events_are_valid(self) -> None:
        source_url = "https://www.instagram.com/p/Dbii2xfTw5J/"
        events = [
            event
            for event in load_manual_events()
            if event["source_url"] == source_url
        ]

        self.assertEqual(11, len(events))
        self.assertEqual(
            [
                "2026-08-10",
                "2026-08-12",
                "2026-08-13",
                "2026-08-18",
                "2026-08-19",
                "2026-08-20",
                "2026-08-24",
                "2026-08-25",
                "2026-08-26",
                "2026-08-27",
                "2026-08-28",
            ],
            [event["event_date"] for event in events],
        )

        for event in events:
            self.assertEqual("hagakurey", event["organization_id"])
            self.assertEqual(
                "HAGAKUREY 8月平日夜稽古",
                event["title"],
            )
            self.assertEqual("21:00", event["start_time"])
            self.assertEqual("22:30", event["end_time"])
            self.assertEqual(
                "墨田区総合体育館",
                event["venue"],
            )
            self.assertIsNone(event["fee"])
            self.assertFalse(event["application_required"])
            self.assertEqual(
                "contact_required",
                event["participation_type"],
            )
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])

    def test_hagakurey_november_events_are_valid(self) -> None:
        weekend_source = "https://www.instagram.com/p/De1-HaYTBzP/"
        match_source = "https://www.instagram.com/p/De5oRHjTcZz/"
        weeknight_source = "https://www.instagram.com/p/De1-irCTe3w/"
        events = [
            event
            for event in load_manual_events()
            if event["source_url"] in {
                weekend_source,
                match_source,
                weeknight_source,
            }
        ]

        weekend_schedules = {
            "2026-11-07": ("17:00", "19:00", "渋谷区スポーツセンター"),
            "2026-11-08": ("18:00", "21:00", "墨田区総合体育館"),
            "2026-11-14": (
                "15:00",
                "18:00",
                "中央区総合スポーツセンター",
            ),
            "2026-11-15": ("19:00", "21:00", "渋谷区スポーツセンター"),
            "2026-11-21": ("15:00", "18:00", "墨田区総合体育館"),
            "2026-11-22": ("18:00", "21:00", "墨田区総合体育館"),
            "2026-11-28": ("17:00", "19:00", "渋谷区スポーツセンター"),
            "2026-11-29": ("18:00", "21:00", "墨田区総合体育館"),
        }
        weeknight_dates = [
            "2026-11-05",
            "2026-11-06",
            "2026-11-10",
            "2026-11-12",
            "2026-11-13",
            "2026-11-20",
            "2026-11-25",
            "2026-11-26",
            "2026-11-27",
        ]

        self.assertEqual(17, len(events))
        events_by_date = {event["event_date"]: event for event in events}
        self.assertEqual(
            sorted([*weekend_schedules, *weeknight_dates]),
            sorted(events_by_date),
        )

        for event_date, (start, end, venue) in weekend_schedules.items():
            event = events_by_date[event_date]
            if event_date in {"2026-11-21", "2026-11-28"}:
                self.assertEqual(match_source, event["source_url"])
                self.assertEqual("HAGAKUREY 11月練習試合", event["title"])
                self.assertEqual("adult_renseikai", event["event_type"])
            else:
                self.assertEqual(weekend_source, event["source_url"])
                self.assertEqual("HAGAKUREY 11月土日稽古", event["title"])
                self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual(start, event["start_time"])
            self.assertEqual(end, event["end_time"])
            self.assertEqual(venue, event["venue"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertIsNone(event["fee"])
            if venue == "墨田区総合体育館":
                self.assertEqual(
                    "東京都墨田区錦糸4-15-1",
                    event["address"],
                )
                self.assertIn("JR錦糸町駅北口", event["access"])
            else:
                self.assertIsNone(event["address"])
                self.assertIsNone(event["access"])
            self.assertEqual(
                (date.fromisoformat(event_date) - timedelta(days=1)).isoformat(),
                event["review_due_at"],
            )

        for event_date in weeknight_dates:
            event = events_by_date[event_date]
            self.assertEqual(weeknight_source, event["source_url"])
            self.assertEqual("HAGAKUREY 11月平日夜練", event["title"])
            self.assertEqual("21:00", event["start_time"])
            self.assertEqual("22:30", event["end_time"])
            self.assertEqual("墨田区総合体育館", event["venue"])
            self.assertEqual("contact_required", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertIsNone(event["fee"])
            self.assertIn("初参加者はDM", event["raw_note"])

    def test_hagakurey_december_january_events_are_valid(self) -> None:
        source_url = "https://www.instagram.com/p/DgNdSHOTDeT/"
        events = [
            event
            for event in load_manual_events()
            if event["source_url"] == source_url
        ]
        expected = {
            "2026-12-05": (
                "15:00",
                "18:00",
                "墨田区総合体育館",
                "練習試合＋地稽古",
                "adult_renseikai",
            ),
            "2026-12-06": (
                "15:00",
                "18:00",
                "墨田区総合体育館",
                "Over40稽古会",
                "open_keiko",
            ),
            "2026-12-12": (
                "15:00",
                "18:00",
                "渋谷区スポーツセンター",
                "女子練習試合＆男子練習試合",
                "adult_renseikai",
            ),
            "2026-12-13": (
                "18:00",
                "21:00",
                "墨田区総合体育館",
                "通常稽古",
                "open_keiko",
            ),
            "2026-12-19": (
                "18:00",
                "21:00",
                "墨田区総合体育館",
                "通常稽古",
                "open_keiko",
            ),
            "2026-12-20": (
                "18:00",
                "21:00",
                "墨田区総合体育館",
                "練習試合＋地稽古",
                "adult_renseikai",
            ),
            "2026-12-26": (
                "17:00",
                "19:00",
                "渋谷区スポーツセンター",
                "練習試合＋地稽古",
                "adult_renseikai",
            ),
            "2026-12-27": (
                "15:00",
                "18:00",
                "中央区総合スポーツセンター",
                "通常稽古",
                "open_keiko",
            ),
            "2026-12-29": (
                "12:00",
                "15:00",
                "墨田区総合体育館",
                "通常稽古",
                "open_keiko",
            ),
            "2026-12-30": (
                "18:00",
                "22:00",
                "BumB東京スポーツ文化館",
                "通常稽古",
                "open_keiko",
            ),
            "2026-12-31": (
                "14:00",
                "16:00",
                "BumB東京スポーツ文化館",
                "通常稽古",
                "open_keiko",
            ),
            "2027-01-01": (
                "14:00",
                "16:00",
                "BumB東京スポーツ文化館",
                "通常稽古",
                "open_keiko",
            ),
            "2027-01-02": (
                "14:00",
                "16:00",
                "BumB東京スポーツ文化館",
                "通常稽古",
                "open_keiko",
            ),
            "2027-01-03": (
                "12:00",
                "15:00",
                "墨田区総合体育館",
                "通常稽古",
                "open_keiko",
            ),
            "2027-01-04": (
                "18:00",
                "21:00",
                "墨田区総合体育館",
                "通常稽古",
                "open_keiko",
            ),
        }

        self.assertEqual(15, len(events))
        events_by_date = {event["event_date"]: event for event in events}
        self.assertEqual(list(expected), list(events_by_date))
        for event_date, (start, end, venue, title, event_type) in expected.items():
            event = events_by_date[event_date]
            self.assertEqual("hagakurey", event["organization_id"])
            self.assertEqual("HAGAKUREY", event["organization_name"])
            self.assertEqual("東京都", event["area"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            self.assertEqual(start, event["start_time"])
            self.assertEqual(end, event["end_time"])
            self.assertEqual(venue, event["venue"])
            self.assertEqual(title, event["title"])
            self.assertEqual(event_type, event["event_type"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("学生無料", event["fee"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual(
                "2026-11-27T10:25:59+09:00",
                event["verified_at"],
            )
            self.assertEqual(
                (date.fromisoformat(event_date) - timedelta(days=1)).isoformat(),
                event["review_due_at"],
            )
            self.assertIn("学生は参加費無料", event["raw_note"])
            self.assertIn("一般の参加費", event["raw_note"])

        self.assertIn("男女分けて練習試合", events_by_date["2026-12-12"]["raw_note"])


    def test_hagakurey_september_events_are_valid(self) -> None:
        source_url = "https://www.instagram.com/p/DcgkP0szPim/"
        events = [
            event
            for event in load_manual_events()
            if event["source_url"] == source_url
        ]

        expected_schedules = {
            "2026-09-05": ("15:00", "18:00", "墨田区総合体育館"),
            "2026-09-06": ("18:00", "21:00", "墨田区総合体育館"),
            "2026-09-12": (
                "15:00",
                "18:00",
                "中央区総合スポーツセンター",
            ),
            "2026-09-13": ("18:00", "21:00", "墨田区総合体育館"),
            "2026-09-19": (
                "15:00",
                "18:00",
                "中央区総合スポーツセンター",
            ),
            "2026-09-20": ("09:00", "12:00", "江東区スポーツ会館"),
            "2026-09-22": (
                "18:00",
                "20:00",
                "BumB東京スポーツ文化館",
            ),
            "2026-09-26": (
                "19:00",
                "21:00",
                "渋谷区スポーツセンター",
            ),
            "2026-09-27": ("15:00", "18:00", "墨田区総合体育館"),
        }

        self.assertEqual(9, len(events))
        self.assertEqual(
            list(expected_schedules),
            [event["event_date"] for event in events],
        )

        for event in events:
            expected_start, expected_end, expected_venue = (
                expected_schedules[event["event_date"]]
            )
            self.assertEqual("hagakurey", event["organization_id"])
            self.assertEqual(expected_start, event["start_time"])
            self.assertEqual(expected_end, event["end_time"])
            self.assertEqual(expected_venue, event["venue"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual("500円／回", event["fee"])
            self.assertFalse(event["application_required"])
            self.assertEqual(
                "contact_required",
                event["participation_type"],
            )
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])

        events_by_date = {
            event["event_date"]: event
            for event in events
        }
        for event_date in {"2026-09-12", "2026-09-19"}:
            self.assertEqual(
                "HAGAKUREY 9月土日稽古",
                events_by_date[event_date]["title"],
            )
            self.assertIn(
                "練習試合",
                events_by_date[event_date]["raw_note"],
            )

        special_event = events_by_date["2026-09-22"]
        self.assertEqual("HAGAKUREY 特別稽古会", special_event["title"])
        self.assertIn("特別稽古会", special_event["raw_note"])
        self.assertIn(
            "HAGAKUREYオープン剣道大会のゲスト",
            special_event["raw_note"],
        )


    def test_hagakurey_september_weeknight_events_are_valid(self) -> None:
        source_url = "https://www.instagram.com/p/DcnN8Glzbmq/"
        events = [
            event
            for event in load_manual_events()
            if event["source_url"] == source_url
        ]
        expected_dates = [
            "2026-09-01",
            "2026-09-02",
            "2026-09-03",
            "2026-09-04",
            "2026-09-07",
            "2026-09-08",
            "2026-09-09",
            "2026-09-10",
            "2026-09-11",
            "2026-09-15",
            "2026-09-16",
            "2026-09-17",
            "2026-09-18",
            "2026-09-24",
            "2026-09-25",
            "2026-09-28",
            "2026-09-29",
            "2026-09-30",
        ]

        self.assertEqual(18, len(events))
        self.assertEqual(
            expected_dates,
            [event["event_date"] for event in events],
        )

        for event in events:
            expected_times = (
                ("18:00", "21:00")
                if event["event_date"] == "2026-09-25"
                else ("21:00", "22:30")
            )
            self.assertEqual("hagakurey", event["organization_id"])
            self.assertEqual("HAGAKUREY 9月平日夜練", event["title"])
            self.assertEqual(expected_times[0], event["start_time"])
            self.assertEqual(expected_times[1], event["end_time"])
            self.assertEqual("墨田区総合体育館", event["venue"])
            self.assertEqual("東京都", event["area"])
            self.assertEqual(
                "東京都墨田区錦糸4-15-1",
                event["address"],
            )
            self.assertEqual(
                "JR錦糸町駅北口から徒歩約5分／"
                "東京メトロ半蔵門線錦糸町駅3・4番出口から徒歩約5分",
                event["access"],
            )
            self.assertIsNone(event["fee"])
            self.assertFalse(event["application_required"])
            self.assertEqual(
                "contact_required",
                event["participation_type"],
            )
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            expected_review_due_at = (
                date.fromisoformat(event["event_date"]) - timedelta(days=1)
            ).isoformat()
            self.assertEqual(expected_review_due_at, event["review_due_at"])
            self.assertIn("アテンド", event["raw_note"])


    def test_hagakurey_october_weekend_events_are_valid(self) -> None:
        source_url = "https://www.instagram.com/p/DduBH7zz988/"
        events = [
            event
            for event in load_manual_events()
            if event["source_url"] == source_url
        ]
        expected_schedules = {
            "2026-10-03": (
                "HAGAKUREY 10月通常稽古",
                "19:00",
                "21:00",
                "渋谷区スポーツセンター",
                "通常稽古",
            ),
            "2026-10-04": (
                "HAGAKUREY 10月練習試合",
                "15:00",
                "17:00",
                "渋谷区スポーツセンター",
                "練習試合",
            ),
            "2026-10-10": (
                "HAGAKUREY 10月昇段審査稽古会",
                "15:00",
                "18:00",
                "墨田区総合体育館",
                "昇段審査稽古会",
            ),
            "2026-10-11": (
                "HAGAKUREY 10月練習試合",
                "17:00",
                "19:00",
                "渋谷区スポーツセンター",
                "練習試合",
            ),
            "2026-10-12": (
                "HAGAKUREY 10月通常稽古",
                "19:00",
                "21:00",
                "渋谷区スポーツセンター",
                "通常稽古",
            ),
            "2026-10-17": (
                "HAGAKUREY 10月通常稽古",
                "15:00",
                "18:00",
                "墨田区総合体育館",
                "通常稽古",
            ),
            "2026-10-18": (
                "HAGAKUREY 10月練習試合",
                "15:00",
                "18:00",
                "墨田区総合体育館",
                "練習試合",
            ),
            "2026-10-24": (
                "HAGAKUREY 10月練習試合",
                "15:00",
                "18:00",
                "墨田区総合体育館",
                "練習試合",
            ),
            "2026-10-25": (
                "HAGAKUREY 10月通常稽古",
                "18:00",
                "21:00",
                "墨田区総合体育館",
                "通常稽古",
            ),
        }

        self.assertEqual(9, len(events))
        self.assertEqual(
            list(expected_schedules),
            [event["event_date"] for event in events],
        )

        for event in events:
            (
                expected_title,
                expected_start,
                expected_end,
                expected_venue,
                expected_content,
            ) = expected_schedules[event["event_date"]]
            self.assertEqual("hagakurey", event["organization_id"])
            self.assertEqual(expected_title, event["title"])
            expected_event_type = (
                "adult_renseikai"
                if expected_content == "練習試合"
                else "open_keiko"
            )
            self.assertEqual(expected_event_type, event["event_type"])
            self.assertEqual(expected_start, event["start_time"])
            self.assertEqual(expected_end, event["end_time"])
            self.assertEqual(expected_venue, event["venue"])
            self.assertEqual("東京都", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertIsNone(event["fee"])
            self.assertFalse(event["application_required"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertEqual(source_url, event["source_url"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            self.assertEqual(
                (date.fromisoformat(event["event_date"]) - timedelta(days=1)).isoformat(),
                event["review_due_at"],
            )
            self.assertIn("初心者から経験者まで参加歓迎", event["raw_note"])
            self.assertIn(expected_content, event["raw_note"])

        self.assertEqual(events, select_events(events, "all"))
        self.assertEqual(
            [event for event in events if event["event_type"] == "open_keiko"],
            select_events(events, "keiko"),
        )
        self.assertEqual(
            [
                event
                for event in events
                if event["event_type"] == "adult_renseikai"
            ],
            select_events(events, "renseikai"),
        )


    def test_hagakurey_october_weeknight_events_are_valid(self) -> None:
        source_url = "https://www.instagram.com/p/DdxjrhFTKOM/"
        events = [event for event in load_manual_events() if event["source_url"] == source_url]
        expected_dates = [
            "2026-10-05", "2026-10-06", "2026-10-07", "2026-10-08", "2026-10-09",
            "2026-10-13", "2026-10-15", "2026-10-16", "2026-10-20", "2026-10-21",
            "2026-10-22", "2026-10-26", "2026-10-28", "2026-10-29", "2026-10-30",
        ]
        self.assertEqual(expected_dates, [event["event_date"] for event in events])
        for event in events:
            self.assertEqual("HAGAKUREY 10月平日夜練", event["title"])
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual("21:00", event["start_time"])
            self.assertEqual("22:30", event["end_time"])
            self.assertEqual("墨田区総合体育館", event["venue"])
            self.assertEqual("東京都墨田区錦糸4-15-1", event["address"])
            self.assertEqual("contact_required", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual(
                (date.fromisoformat(event["event_date"]) - timedelta(days=1)).isoformat(),
                event["review_due_at"],
            )
            self.assertIn("レベル・年齢・性別不問", event["raw_note"])


    def test_kent_ladies_event_is_valid(self) -> None:
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "kent_ladies"
        ]

        self.assertEqual(3, len(events))
        self.assertEqual(
            ["2026-08-30", "2026-09-12", "2026-10-24"],
            [event["event_date"] for event in events],
        )

        august_event = events[0]
        self.assertEqual("日", august_event["weekday"])
        self.assertEqual(
            "kent女子稽古会 8月30日稽古",
            august_event["title"],
        )
        self.assertEqual("12:30", august_event["start_time"])
        self.assertEqual("15:00", august_event["end_time"])
        self.assertEqual(
            "文京スポーツセンター4階",
            august_event["venue"],
        )
        self.assertEqual("500円", august_event["fee"])
        self.assertEqual("anyone", august_event["participation_type"])
        self.assertFalse(august_event["application_required"])
        self.assertEqual("manual", august_event["update_mode"])
        self.assertEqual("sns", august_event["source_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DaW0XADE927/",
            august_event["source_url"],
        )

        september_event = events[1]
        self.assertEqual(
            "kent_ladies-20260912-1230-8547d672",
            september_event["event_id"],
        )
        self.assertEqual("kent女子稽古会", september_event["organization_name"])
        self.assertEqual("土", september_event["weekday"])
        self.assertEqual(
            "kent女子稽古会 9月12日稽古",
            september_event["title"],
        )
        self.assertEqual("12:30", september_event["start_time"])
        self.assertEqual("15:00", september_event["end_time"])
        self.assertEqual(
            "文京スポーツセンター4階",
            september_event["venue"],
        )
        self.assertEqual("東京都", september_event["area"])
        self.assertIsNone(september_event["address"])
        self.assertIsNone(september_event["access"])
        self.assertEqual("500円", september_event["fee"])
        self.assertEqual(
            "contact_required",
            september_event["participation_type"],
        )
        self.assertFalse(september_event["application_required"])
        self.assertEqual("manual", september_event["update_mode"])
        self.assertEqual("sns", september_event["source_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DcxTARJk4ur/",
            september_event["source_url"],
        )
        self.assertEqual("2026-09-11", september_event["review_due_at"])
        self.assertIn("成人女性対象", september_event["raw_note"])
        self.assertIn("高校生以下は保護者同伴", september_event["raw_note"])
        self.assertIn("DMまたはオープンチャット", september_event["raw_note"])

        october_event = events[2]
        self.assertEqual(
            "kent_ladies-20261024-1530-2c9e25df",
            october_event["event_id"],
        )
        self.assertEqual("kent女子稽古会", october_event["organization_name"])
        self.assertEqual("土", october_event["weekday"])
        self.assertEqual(
            "kent女子稽古会 10月24日稽古",
            october_event["title"],
        )
        self.assertEqual("15:30", october_event["start_time"])
        self.assertEqual("18:00", october_event["end_time"])
        self.assertEqual(
            "文京スポーツセンター4階",
            october_event["venue"],
        )
        self.assertEqual("東京都", october_event["area"])
        self.assertIsNone(october_event["address"])
        self.assertIsNone(october_event["access"])
        self.assertEqual("500円", october_event["fee"])
        self.assertEqual(
            "anyone",
            october_event["participation_type"],
        )
        self.assertFalse(october_event["application_required"])
        self.assertEqual("open_keiko", october_event["event_type"])
        self.assertEqual("manual", october_event["update_mode"])
        self.assertEqual("sns", october_event["source_type"])
        self.assertEqual(
            "https://www.instagram.com/p/Dd9J5xgk-Z1/",
            october_event["source_url"],
        )
        self.assertEqual("2026-10-23", october_event["review_due_at"])
        self.assertIn("成人女性", october_event["raw_note"])
        self.assertIn("DMまたは", october_event["raw_note"])


    def test_kendo_jo_tateyo_event_is_valid_and_linked_to_organization(
        self,
    ) -> None:
        organizations = load_organizations()
        organization = find_organization(
            organizations,
            "kendo_jo_tateyo",
        )
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "kendo_jo_tateyo"
        ]

        self.assertEqual("ケンドウジョウタテヨ", organization.name)
        self.assertEqual("千葉県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/kendo_jo_tateyo/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual(4, len(events))

        event = events[0]
        self.assertEqual(
            "kendo_jo_tateyo-20260923-1300-d41ad868",
            event["event_id"],
        )
        self.assertEqual("ケンドウジョウタテヨ", event["organization_name"])
        self.assertEqual("リバ剣女子稽古会", event["title"])
        self.assertEqual("2026-09-23", event["event_date"])
        self.assertEqual("水", event["weekday"])
        self.assertEqual("13:00", event["start_time"])
        self.assertEqual("15:00", event["end_time"])
        self.assertEqual("YohaSアリーナ1F剣道場", event["venue"])
        self.assertEqual("千葉県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("500円", event["fee"])
        self.assertTrue(event["application_required"])
        self.assertEqual(
            "registration_required",
            event["participation_type"],
        )
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual(
            "https://www.instagram.com/kendo_jo_tateyo/p/DcpPKvKywS4/",
            event["source_url"],
        )
        self.assertEqual("2026-09-22", event["review_due_at"])
        self.assertIn("成人女性限定", event["raw_note"])
        self.assertIn("申込は公式投稿のQRから", event["raw_note"])

        october_event = events[1]
        self.assertEqual(
            "kendo_jo_tateyo-20261011-1900-311cfda0",
            october_event["event_id"],
        )
        self.assertEqual("10月だれでも道場", october_event["title"])
        self.assertEqual("2026-10-11", october_event["event_date"])
        self.assertEqual("日", october_event["weekday"])
        self.assertEqual("19:00", october_event["start_time"])
        self.assertEqual("21:00", october_event["end_time"])
        self.assertEqual(
            "YohaSアリーナ 剣道場",
            october_event["venue"],
        )
        self.assertEqual("千葉県", october_event["area"])
        self.assertIsNone(october_event["address"])
        self.assertEqual("千葉公園駅", october_event["access"])
        self.assertEqual("500円", october_event["fee"])
        self.assertTrue(october_event["application_required"])
        self.assertEqual(
            "registration_required",
            october_event["participation_type"],
        )
        self.assertEqual("open_keiko", october_event["event_type"])
        self.assertEqual("sns", october_event["source_type"])
        self.assertEqual("manual", october_event["update_mode"])
        self.assertEqual("active", october_event["status"])
        self.assertEqual(
            "https://www.instagram.com/p/DdfzJSdiZRX/?img_index=1",
            october_event["source_url"],
        )
        self.assertEqual("2026-10-10", october_event["review_due_at"])
        self.assertIn("フリー参加型の大人稽古会", october_event["raw_note"])
        self.assertIn("高校生以上", october_event["raw_note"])
        self.assertIn("申込フォーム", october_event["raw_note"])
        self.assertIn("締切10/9", october_event["raw_note"])
        self.assertIn("決済リンク", october_event["raw_note"])
        self.assertIn("19:15から準備体操", october_event["raw_note"])

        december_event = events[3]
        self.assertEqual(
            "kendo_jo_tateyo-20261227-1100-f7f06cdf",
            december_event["event_id"],
        )
        self.assertEqual("12月だれでも道場", december_event["title"])
        self.assertEqual("2026-12-27", december_event["event_date"])
        self.assertEqual("日", december_event["weekday"])
        self.assertEqual("11:00", december_event["start_time"])
        self.assertEqual("13:00", december_event["end_time"])
        self.assertEqual("YohaSアリーナ 剣道場", december_event["venue"])
        self.assertEqual("千葉県", december_event["area"])
        self.assertIsNone(december_event["address"])
        self.assertEqual("千葉公園駅", december_event["access"])
        self.assertEqual("500円", december_event["fee"])
        self.assertTrue(december_event["application_required"])
        self.assertEqual("registration_required", december_event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DgpBSJ0klZn/?img_index=1",
            december_event["source_url"],
        )
        self.assertEqual("2026-12-24", december_event["review_due_at"])
        self.assertIn("高校生以上", december_event["raw_note"])
        self.assertIn("申込締切は12月25日", december_event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>ケンドウジョウタテヨ</h3>", index_html)

    def test_kendo_jo_tateyo_november_daredemo(self) -> None:
        events = [
            event for event in load_manual_events()
            if event["organization_id"] == "kendo_jo_tateyo"
            and event["event_date"] == "2026-11-29"
        ]
        self.assertEqual(1, len(events))
        event = events[0]
        expected = {
            "event_id": "kendo_jo_tateyo-20261129-1900-7a10ea3f",
            "organization_name": "ケンドウジョウタテヨ",
            "title": "11月だれでも道場",
            "weekday": "日",
            "start_time": "19:00",
            "end_time": "21:00",
            "venue": "YohaSアリーナ 剣道場",
            "area": "千葉県",
            "address": None,
            "access": "千葉公園駅",
            "fee": "500円",
            "application_required": True,
            "participation_type": "registration_required",
            "event_type": "open_keiko",
            "source_type": "sns",
            "update_mode": "manual",
            "status": "active",
            "source_url": "https://www.instagram.com/p/DeZSOgTia83/?img_index=1",
            "review_due_at": "2026-11-26",
        }
        for field, value in expected.items():
            with self.subTest(field=field):
                self.assertEqual(value, event[field])
        for note in ("高校生以上", "フリー参加型の大人稽古会", "締切11/27",
                     "確認メール", "決済リンク", "19:15から準備体操"):
            self.assertIn(note, event["raw_note"])

    def test_ut_kendo_new_year_keiko_is_valid_and_listed(self) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "ut_kendo")
        events = [
            event for event in load_manual_events()
            if event["organization_id"] == "ut_kendo"
        ]

        self.assertEqual("東京大学運動会剣道部", organization.name)
        self.assertEqual("東京都", organization.area)
        self.assertEqual("https://utkendo.com/", organization.website_url)
        self.assertEqual("official_site", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual(1, len(events))

        expected = [
            (
                "ut_kendo-20270102-1115-8fecdc57",
                "七徳堂新年稽古会（青年の部）",
                "11:15",
                "12:30",
                "青年の部（大学生・社会人）",
            ),
        ]
        for event, (event_id, title, start, end, division) in zip(events, expected):
            self.assertEqual(event_id, event["event_id"])
            self.assertEqual(title, event["title"])
            self.assertEqual("2027-01-02", event["event_date"])
            self.assertEqual("土", event["weekday"])
            self.assertEqual(start, event["start_time"])
            self.assertEqual(end, event["end_time"])
            self.assertEqual("東京大学本郷キャンパス 七徳堂", event["venue"])
            self.assertEqual("東京都", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertIsNone(event["fee"])
            self.assertTrue(event["application_required"])
            self.assertEqual("registration_required", event["participation_type"])
            self.assertEqual("https://www.instagram.com/p/Dgo3INCB_kr/", event["source_url"])
            self.assertEqual("official_site", event["source_type"])
            self.assertEqual("2026-12-20", event["review_due_at"])
            self.assertIn(division, event["raw_note"])
            self.assertIn("部員以外も参加可能", event["raw_note"])
            self.assertIn("申込締切は2026年12月21日", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>東京大学運動会剣道部</h3>", index_html)


    def test_kendo_labo_event_is_valid_and_linked_to_organization(
        self,
    ) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "kendo_labo")
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "kendo_labo"
            and event["event_date"] < "2026-12-01"
        ]

        self.assertEqual("剣道LABO", organization.name)
        self.assertEqual("東京都", organization.area)
        self.assertEqual(
            "https://www.instagram.com/kendo_labo/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual(1, len(events))

        event = events[0]
        self.assertEqual(
            "kendo_labo-20260919-1540-4701fc9e",
            event["event_id"],
        )
        self.assertEqual("剣道LABO", event["organization_name"])
        self.assertEqual("剣道LABO 稽古会", event["title"])
        self.assertEqual("2026-09-19", event["event_date"])
        self.assertEqual("土", event["weekday"])
        self.assertEqual("15:40", event["start_time"])
        self.assertEqual("18:40", event["end_time"])
        self.assertEqual(
            "新宿コズミックセンター剣道場",
            event["venue"],
        )
        self.assertEqual("東京都", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("各回1,000円", event["fee"])
        self.assertTrue(event["application_required"])
        self.assertEqual(
            "registration_required",
            event["participation_type"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual(
            "https://www.instagram.com/p/DczRzpKTat0/",
            event["source_url"],
        )
        self.assertEqual("2026-09-18", event["review_due_at"])
        self.assertIn("社会人対象", event["raw_note"])
        self.assertIn("定員15名程度", event["raw_note"])
        self.assertIn("事前申込必須", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>剣道LABO</h3>", index_html)

    def test_kendo_labo_december_event_is_valid(self) -> None:
        event = next(
            event for event in load_manual_events()
            if event["organization_id"] == "kendo_labo"
            and event["event_date"] == "2026-12-26"
        )
        self.assertEqual("剣道LABO 稽古会", event["title"])
        self.assertEqual("15:40", event["start_time"])
        self.assertEqual("18:40", event["end_time"])
        self.assertEqual("新宿コズミックセンター剣道場", event["venue"])
        self.assertEqual("1,000円", event["fee"])
        self.assertEqual("registration_required", event["participation_type"])
        self.assertTrue(event["application_required"])
        self.assertEqual("https://www.instagram.com/p/DgbBmEwT17c/", event["source_url"])


    def test_waguri_kendo_event_is_valid_and_linked_to_organization(
        self,
    ) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "waguri_kendo")
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "waguri_kendo"
        ]

        self.assertEqual("一風会", organization.name)
        self.assertEqual("埼玉県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/waguri_kendo/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual("unknown", organization.default_participation_type)
        self.assertIsNone(organization.default_application_required)
        self.assertEqual(7, len(events))

        event = events[0]
        self.assertEqual(
            "waguri_kendo-20260919-1300-282c2f6d",
            event["event_id"],
        )
        self.assertEqual("一風会", event["organization_name"])
        self.assertEqual("一風会 稽古会", event["title"])
        self.assertEqual("2026-09-19", event["event_date"])
        self.assertEqual("土", event["weekday"])
        self.assertEqual("13:00", event["start_time"])
        self.assertEqual("15:00", event["end_time"])
        self.assertEqual("越谷総合体育館", event["venue"])
        self.assertEqual("埼玉県", event["area"])
        self.assertEqual(
            "埼玉県越谷市増林2丁目33番地",
            event["address"],
        )
        self.assertIsNone(event["access"])
        self.assertEqual("1人200円", event["fee"])
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual(
            "https://www.instagram.com/p/DckZrBeTZnx/",
            event["source_url"],
        )
        self.assertEqual("2026-09-18", event["review_due_at"])
        self.assertEqual(
            "社会人向けオープン稽古。経験・年齢・所属を問わず参加可能。",
            event["raw_note"],
        )

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>一風会</h3>", index_html)

        added = {
            event["event_date"]: event
            for event in events
            if event["event_date"] not in {
                "2026-09-19",
                "2027-01-09",
                "2027-01-17",
            }
        }
        self.assertEqual(
            {"2026-10-25", "2026-11-02", "2026-11-21", "2026-12-10"},
            set(added),
        )
        self.assertEqual(
            {
                "2026-10-25": ("13:00", "15:30", "https://www.instagram.com/p/Dd6VqeqzzYC/", "2026-10-24"),
                "2026-11-02": ("19:00", "21:00", "https://www.instagram.com/p/Dd6XE3jTd_u/", "2026-11-01"),
                "2026-11-21": ("13:00", "15:30", "https://www.instagram.com/p/DfT87sfzxAK/", "2026-11-20"),
                "2026-12-10": ("19:00", "21:30", "https://www.instagram.com/p/DfT87sfzxAK/", "2026-12-09"),
            },
            {date: (event["start_time"], event["end_time"], event["source_url"], event["review_due_at"]) for date, event in added.items()},
        )
        for event in added.values():
            self.assertEqual("一風会 稽古会", event["title"])
            self.assertEqual("越谷市立総合体育館 2階 武道場", event["venue"])
            self.assertEqual("open_keiko", event["event_type"])
        for date in ("2026-10-25", "2026-11-02"):
            event = added[date]
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
        for date in ("2026-11-21", "2026-12-10"):
            event = added[date]
            self.assertEqual("埼玉県", event["area"])
            self.assertEqual("埼玉県越谷市増林2丁目33番地", event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual("1人300円", event["fee"])
            self.assertEqual("contact_required", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            self.assertIn("リバ剣や気軽に剣道やりたい方", event["raw_note"])
            self.assertIn("参加費は1人300円", event["raw_note"])


    def test_kizunakai_events_are_valid(self) -> None:
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "kizunakai"
        ]

        self.assertEqual(9, len(events))

        events_by_date = {
            event["event_date"]: event
            for event in events
        }

        self.assertEqual(
            {
                "2026-08-14",
                "2026-08-27",
                "2026-09-11",
                "2026-10-02",
                "2026-10-23",
                "2026-11-05",
                "2026-11-27",
                "2026-12-11",
                "2026-12-28",
            },
            set(events_by_date),
        )

        event = events_by_date["2026-08-14"]

        self.assertEqual("金", event["weekday"])
        self.assertEqual("絆剱会 ゆる稽古会", event["title"])
        self.assertEqual("19:00", event["start_time"])
        self.assertEqual("21:30", event["end_time"])
        self.assertEqual(
            "川越市名細市民センター 多目的室",
            event["venue"],
        )
        self.assertEqual(
            "一般200円／大学生以下100円",
            event["fee"],
        )
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("sns", event["source_type"])
        self.assertEqual(
            "https://www.instagram.com/p/Db2tH9hhkNr/",
            event["source_url"],
        )

        event = events_by_date["2026-08-27"]

        self.assertEqual("木", event["weekday"])
        self.assertEqual("絆剱会 ゆる稽古会", event["title"])
        self.assertEqual("20:00", event["start_time"])
        self.assertEqual("22:00", event["end_time"])
        self.assertEqual(
            "坂戸市 入西地域交流センター 多目的ホール",
            event["venue"],
        )
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual(
            "一般200円／大学生以下100円",
            event["fee"],
        )
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("sns", event["source_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DcXxOuzN1ne/",
            event["source_url"],
        )

        event = events_by_date["2026-09-11"]

        self.assertEqual(
            "kizunakai-20260911-1900-5814fc6b",
            event["event_id"],
        )
        self.assertEqual("絆剱会", event["organization_name"])
        self.assertEqual("絆剱会 ゆる稽古会", event["title"])
        self.assertEqual("2026-09-11", event["event_date"])
        self.assertEqual("金", event["weekday"])
        self.assertEqual("19:00", event["start_time"])
        self.assertEqual("21:30", event["end_time"])
        self.assertEqual(
            "川越市名細市民センター 多目的ホール",
            event["venue"],
        )
        self.assertEqual("埼玉県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual(
            "一般200円／大学生以下100円",
            event["fee"],
        )
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DcxHi8apVaH/",
            event["source_url"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-09-10", event["review_due_at"])
        self.assertIn("参加自由", event["raw_note"])
        self.assertIn("途中参加OK", event["raw_note"])
        self.assertIn("エアコン完備", event["raw_note"])

        event = events_by_date["2026-10-23"]

        self.assertEqual(
            "kizunakai-20261023-1900-d33a9d2a",
            event["event_id"],
        )
        self.assertEqual("絆剱会", event["organization_name"])
        self.assertEqual("絆剱会ゆる稽古会", event["title"])
        self.assertEqual("2026-10-23", event["event_date"])
        self.assertEqual("金", event["weekday"])
        self.assertEqual("19:00", event["start_time"])
        self.assertEqual("21:30", event["end_time"])
        self.assertEqual("名細市民センター 多目的ホール", event["venue"])
        self.assertEqual("埼玉県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("一般200円／大学生以下100円", event["fee"])
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DeGIGAepqba/",
            event["source_url"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-10-05T12:18:48+09:00", event["verified_at"])
        self.assertEqual("2026-10-22", event["review_due_at"])
        self.assertIn("参加自由", event["raw_note"])
        self.assertIn("途中参加可", event["raw_note"])
        self.assertIn("20名程度で締切る", event["raw_note"])

        event = events_by_date["2026-11-05"]

        self.assertEqual(
            "kizunakai-20261105-2000-9b8149d3",
            event["event_id"],
        )
        self.assertEqual("絆剱会", event["organization_name"])
        self.assertEqual("絆剱会ゆる稽古会", event["title"])
        self.assertEqual("2026-11-05", event["event_date"])
        self.assertEqual("木", event["weekday"])
        self.assertEqual("20:00", event["start_time"])
        self.assertEqual("22:00", event["end_time"])
        self.assertEqual(
            "坂戸市 大家地域交流センター 多目的ホール",
            event["venue"],
        )
        self.assertEqual("埼玉県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("一般200円／大学生以下100円", event["fee"])
        self.assertFalse(event["application_required"])
        self.assertEqual("contact_required", event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/De4MER2hIIc/",
            event["source_url"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-10-26T11:08:03+09:00", event["verified_at"])
        self.assertEqual("2026-11-04", event["review_due_at"])
        self.assertIn("20名程度で締め切り", event["raw_note"])
        self.assertIn("参加希望者は連絡", event["raw_note"])

        event = events_by_date["2026-10-02"]

        self.assertEqual(
            "kizunakai-20261002-1900-c0e1b2ce",
            event["event_id"],
        )
        self.assertEqual("絆剱会", event["organization_name"])
        self.assertEqual("絆剱会ゆる稽古会", event["title"])
        self.assertEqual("2026-10-02", event["event_date"])
        self.assertEqual("金", event["weekday"])
        self.assertEqual("19:00", event["start_time"])
        self.assertEqual("21:30", event["end_time"])
        self.assertEqual("名細市民センター 多目的室", event["venue"])
        self.assertEqual("埼玉県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("一般200円／大学生以下100円", event["fee"])
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DdeG_rZxFW8/",
            event["source_url"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-09-25T06:22:49+09:00", event["verified_at"])
        self.assertEqual("2026-10-01", event["review_due_at"])
        self.assertIn("参加自由", event["raw_note"])
        self.assertIn("途中参加OK", event["raw_note"])
        self.assertIn("エアコン完備", event["raw_note"])


    def test_gozen_kendo_event_is_valid_and_linked_to_organization(self) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "gozen_kendo")
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "gozen_kendo"
            and event["event_date"] < "2026-12-01"
        ]

        self.assertEqual("悟禅会", organization.name)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual(
            "contact_required",
            organization.default_participation_type,
        )
        self.assertFalse(organization.default_application_required)
        self.assertEqual(13, len(events))
        events_by_date = {
            event["event_date"]: event
            for event in events
        }

        event = events_by_date["2026-08-27"]

        self.assertEqual(
            "gozen_kendo-20260827-0930-541f23f2",
            event["event_id"],
        )
        self.assertEqual("悟禅会 稽古会", event["title"])
        self.assertEqual("2026-08-27", event["event_date"])
        self.assertEqual("木", event["weekday"])
        self.assertEqual("09:30", event["start_time"])
        self.assertEqual("11:30", event["end_time"])
        self.assertEqual(
            "新宿区スポーツセンター 4F",
            event["venue"],
        )
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertIsNone(event["fee"])
        self.assertFalse(event["application_required"])
        self.assertEqual("contact_required", event["participation_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("sns", event["source_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DbhdpUxPJdF/",
            event["source_url"],
        )

        expected_schedules = {
            "2026-09-02": (
                "10:00",
                "12:00",
                "神奈川県立武道館",
                "神奈川県",
                "当日の人数次第",
                "2026-09-01",
                "貸切利用",
            ),
            "2026-09-03": (
                "09:30",
                "11:30",
                "新宿区スポーツセンター 4F",
                "東京都",
                "400円",
                "2026-09-02",
                "個人利用枠",
            ),
            "2026-09-10": (
                "09:30",
                "11:30",
                "新宿区スポーツセンター 4F",
                "東京都",
                "400円",
                "2026-09-09",
                "個人利用枠",
            ),
            "2026-09-17": (
                "09:30",
                "11:30",
                "新宿区スポーツセンター 4F",
                "東京都",
                "400円",
                "2026-09-16",
                "個人利用枠",
            ),
            "2026-09-24": (
                "09:30",
                "11:30",
                "新宿区スポーツセンター 4F",
                "東京都",
                "400円",
                "2026-09-23",
                "個人利用枠",
            ),
            "2026-09-30": (
                "10:00",
                "12:00",
                "神奈川県立武道館",
                "神奈川県",
                "当日の人数次第",
                "2026-09-29",
                "貸切利用",
            ),
        }

        for event_date, expected in expected_schedules.items():
            start, end, venue, area, fee, review_due, usage = expected
            event = events_by_date[event_date]
            self.assertEqual("悟禅会", event["organization_name"])
            self.assertEqual("悟禅会 稽古会", event["title"])
            self.assertEqual(start, event["start_time"])
            self.assertEqual(end, event["end_time"])
            self.assertEqual(venue, event["venue"])
            self.assertEqual(area, event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual(fee, event["fee"])
            self.assertFalse(event["application_required"])
            self.assertEqual(
                "contact_required",
                event["participation_type"],
            )
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual(
                "https://www.instagram.com/p/Dcpr13AvgrP/",
                event["source_url"],
            )
            self.assertEqual(review_due, event["review_due_at"])
            self.assertIn("訂正版", event["raw_note"])
            self.assertIn(usage, event["raw_note"])
            self.assertIn("荒天時", event["raw_note"])
            self.assertIn("追加・変更", event["raw_note"])

        new_expected_schedules = {
            "2026-10-07": (
                "gozen_kendo-20261007-1000-4e837dd9",
                "10:00",
                "12:00",
                "神奈川県立武道館",
                "神奈川県",
                "当日の人数次第",
                "2026-10-06",
            ),
            "2026-10-08": (
                "gozen_kendo-20261008-0930-da30fe7c",
                "09:30",
                "11:30",
                "新宿区スポーツセンター 4F",
                "東京都",
                "400円",
                "2026-10-07",
            ),
            "2026-10-14": (
                "gozen_kendo-20261014-1000-9cd568ff",
                "10:00",
                "12:00",
                "神奈川県立武道館",
                "神奈川県",
                "当日の人数次第",
                "2026-10-13",
            ),
            "2026-10-15": (
                "gozen_kendo-20261015-0930-f03a92cf",
                "09:30",
                "11:30",
                "新宿区スポーツセンター 4F",
                "東京都",
                "400円",
                "2026-10-14",
            ),
            "2026-10-22": (
                "gozen_kendo-20261022-0930-64388450",
                "09:30",
                "11:30",
                "新宿区スポーツセンター 4F",
                "東京都",
                "400円",
                "2026-10-21",
            ),
            "2026-10-29": (
                "gozen_kendo-20261029-0930-a5ff25e6",
                "09:30",
                "11:30",
                "新宿区スポーツセンター 4F",
                "東京都",
                "400円",
                "2026-10-28",
            ),
        }

        for event_date, expected in new_expected_schedules.items():
            event_id, start, end, venue, area, fee, review_due = expected
            event = events_by_date[event_date]
            self.assertEqual(event_id, event["event_id"])
            self.assertEqual("悟禅会", event["organization_name"])
            self.assertEqual("悟禅会 稽古会", event["title"])
            self.assertEqual(start, event["start_time"])
            self.assertEqual(end, event["end_time"])
            self.assertEqual(venue, event["venue"])
            self.assertEqual(area, event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual(fee, event["fee"])
            self.assertFalse(event["application_required"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual(
                "https://www.instagram.com/p/Dd-y6mjyMbZ/",
                event["source_url"],
            )
            self.assertEqual(review_due, event["review_due_at"])
            self.assertIn("皆様の参加歓迎", event["raw_note"])
            self.assertIn("火曜日のみ2日前までの事前連絡制", event["raw_note"])
            self.assertIn("荒天時", event["raw_note"])
            self.assertIn("追加・変更", event["raw_note"])

    def test_gozen_kendo_december_events_are_valid(self) -> None:
        events = [
            event for event in load_manual_events()
            if event["organization_id"] == "gozen_kendo"
            and event["event_date"] >= "2026-12-01"
        ]
        self.assertEqual(
            ["2026-12-03", "2026-12-10", "2026-12-17", "2026-12-23"],
            [event["event_date"] for event in events],
        )
        for event in events:
            self.assertEqual("悟禅会 稽古会", event["title"])
            self.assertEqual("contact_required", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("https://www.instagram.com/p/DgZ2txYy2GY/", event["source_url"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])


    def test_iwaki_kamomekai_event_is_valid_and_linked_to_organization(
        self,
    ) -> None:
        organizations = load_organizations()
        organization = find_organization(
            organizations,
            "iwaki_kamomekai",
        )
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "iwaki_kamomekai"
        ]

        self.assertEqual("磐城鷗会", organization.name)
        self.assertEqual("福島県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/kendo_kamomekai/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual(
            "anyone",
            organization.default_participation_type,
        )
        self.assertFalse(organization.default_application_required)
        self.assertEqual(6, len(events))
        events_by_date = {
            event["event_date"]: event
            for event in events
        }

        event = events_by_date["2026-08-29"]

        self.assertEqual(
            "iwaki_kamomekai-20260829-1700-a2701080",
            event["event_id"],
        )
        self.assertEqual("磐城鷗会", event["organization_name"])
        self.assertEqual("磐城鷗会 稽古", event["title"])
        self.assertEqual("2026-08-29", event["event_date"])
        self.assertEqual("土", event["weekday"])
        self.assertEqual("17:00", event["start_time"])
        self.assertEqual("19:00", event["end_time"])
        self.assertEqual("いわき市役所総合体育館", event["venue"])
        self.assertEqual("福島県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual(
            "体育館の場所代等を人数で均等割り（300円前後）",
            event["fee"],
        )
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("sns", event["source_type"])
        self.assertEqual(
            "https://www.instagram.com/hitachi657/",
            event["source_url"],
        )
        self.assertEqual("2026-08-28", event["review_due_at"])

        event = events_by_date["2026-09-05"]

        self.assertEqual(
            "iwaki_kamomekai-20260905-1700-62f35cc7",
            event["event_id"],
        )
        self.assertEqual("磐城鷗会", event["organization_name"])
        self.assertEqual("磐城鷗会 稽古", event["title"])
        self.assertEqual("土", event["weekday"])
        self.assertEqual("17:00", event["start_time"])
        self.assertIsNone(event["end_time"])
        self.assertEqual("いわき市総合体育館", event["venue"])
        self.assertEqual("福島県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual(
            "体育館の場所代等を人数で均等割り（300円前後）",
            event["fee"],
        )
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("sns", event["source_type"])
        self.assertEqual(
            "https://www.instagram.com/hitachi657/",
            event["source_url"],
        )
        self.assertEqual("2026-09-04", event["review_due_at"])
        self.assertIn("主催者本人のInstagram DM", event["raw_note"])

        expected_new_events = {
            "2026-10-10": (
                "iwaki_kamomekai-20261010-1700-cf50f486",
                "土",
                "17:00",
                "19:00",
                "2026-10-09",
                "2026-09-30T15:26:00+09:00",
            ),
            "2026-10-17": (
                "iwaki_kamomekai-20261017-1300-b683495c",
                "土",
                "13:00",
                "15:00",
                "2026-10-16",
                "2026-09-30T15:26:00+09:00",
            ),
            "2026-11-21": (
                "iwaki_kamomekai-20261121-1700-37e1ba66",
                "土",
                "17:00",
                "19:00",
                "2026-11-20",
                "2026-11-12T07:24:40+09:00",
            ),
            "2026-12-05": (
                "iwaki_kamomekai-20261205-1700-eaccbe72",
                "土",
                "17:00",
                "19:00",
                "2026-12-04",
                "2026-11-13T10:00:56+09:00",
            ),
        }
        for event_date, (
            event_id,
            weekday,
            start_time,
            end_time,
            review_due_at,
            verified_at,
        ) in expected_new_events.items():
            event = events_by_date[event_date]
            self.assertEqual(event_id, event["event_id"])
            self.assertEqual("磐城鷗会", event["organization_name"])
            self.assertEqual("磐城鷗会 稽古", event["title"])
            self.assertEqual(event_date, event["event_date"])
            self.assertEqual(weekday, event["weekday"])
            self.assertEqual(start_time, event["start_time"])
            self.assertEqual(end_time, event["end_time"])
            self.assertEqual("いわき市総合体育館", event["venue"])
            self.assertEqual("福島県", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertIsNone(event["fee"])
            self.assertFalse(event["application_required"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual(
                "https://www.instagram.com/hitachi657/",
                event["source_url"],
            )
            self.assertEqual(verified_at, event["verified_at"])
            self.assertEqual(review_due_at, event["review_due_at"])
            self.assertIn("主催者本人（Instagram: @hitachi657）からのDM", event["raw_note"])
            self.assertIn("プロフィールURL自体に今回の日程掲載があるとは扱わない", event["raw_note"])
            self.assertIn("参加費・住所・アクセス・終了後の予定は未確認", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>磐城鷗会</h3>", index_html)
        self.assertIn("磐城鷗会が月1〜2回程度", index_html)


    def test_seikenkai_inzai_events_are_valid(self) -> None:
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "seikenkai_inzai"
            and event["event_date"] < "2026-12-01"
        ]

        self.assertEqual(11, len(events))
        self.assertEqual(
            [
                "2026-08-21",
                "2026-08-28",
                "2026-09-04",
                "2026-09-11",
                "2026-09-18",
                "2026-09-25",
                "2026-10-02",
                "2026-10-09",
                "2026-10-16",
                "2026-10-23",
                "2026-10-30",
            ],
            [event["event_date"] for event in events],
        )

        for event in events:
            self.assertEqual(
                (
                    "西劔会 8月オープン稽古会"
                    if event["event_date"].startswith("2026-08")
                    else (
                        "西劔会 9月オープン稽古会"
                        if event["event_date"].startswith("2026-09")
                        else "西劔会 10月オープン稽古会"
                    )
                ),
                event["title"],
            )
            self.assertEqual("西劔会", event["organization_name"])
            self.assertEqual("19:00", event["start_time"])
            self.assertEqual("21:00", event["end_time"])
            self.assertEqual(
                "印西市立西の原中学校",
                event["venue"],
            )
            self.assertEqual("無料", event["fee"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual(
                (
                    "https://www.instagram.com/p/DbeucGlzVHK/"
                    if event["event_date"].startswith("2026-08")
                    else (
                        "https://www.instagram.com/p/Dcn1pAlh1Yb/"
                        if event["event_date"].startswith("2026-09")
                        else "https://www.instagram.com/p/Dd6Xs7ZTB4E/"
                    )
                ),
                event["source_url"],
            )

        september_events = [
            event
            for event in events
            if event["event_date"].startswith("2026-09")
        ]
        self.assertEqual(
            ["2026-09-03", "2026-09-10", "2026-09-17", "2026-09-24"],
            [event["review_due_at"] for event in september_events],
        )
        for event in september_events:
            self.assertIn("事前申込は任意・会費なし", event["raw_note"])
            self.assertIn(
                "面をつけて稽古できる方であれば、"
                "小学生から大人まで参加可能",
                event["raw_note"],
            )

        october_events = [
            event
            for event in events
            if event["event_date"].startswith("2026-10")
        ]
        self.assertEqual(
            [
                "2026-10-01",
                "2026-10-08",
                "2026-10-15",
                "2026-10-22",
                "2026-10-29",
            ],
            [event["review_due_at"] for event in october_events],
        )
        for event in october_events:
            self.assertIn("面をつけて稽古できる小学生から大人まで参加可能", event["raw_note"])
            self.assertIn("申込不要・参加費無料", event["raw_note"])

    def test_seikenkai_december_events_are_valid(self) -> None:
        events = [
            event for event in load_manual_events()
            if event["organization_id"] == "seikenkai_inzai"
            and event["event_date"] < "2026-12-30"
            and event["event_date"] >= "2026-12-01"
        ]
        self.assertEqual(["2026-12-04", "2026-12-11", "2026-12-18"], [e["event_date"] for e in events])
        for event in events:
            self.assertEqual("西劔会 12月オープン稽古会", event["title"])
            self.assertEqual("19:00", event["start_time"])
            self.assertEqual("21:00", event["end_time"])
            self.assertEqual("印西市立西の原中学校", event["venue"])
            self.assertEqual("千葉県", event["area"])
            self.assertIsNone(event["fee"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual("https://www.instagram.com/p/DgXmjfkyv8U/", event["source_url"])
            self.assertEqual("manual", event["update_mode"])

    def test_seikenkai_december_30_event_is_valid(self) -> None:
        events = [
            event for event in load_manual_events()
            if event["event_id"] == "seikenkai_inzai-20261230-1900-cc807635"
        ]
        self.assertEqual(1, len(events))
        event = events[0]
        self.assertEqual("西劔会 12月オープン稽古会", event["title"])
        self.assertEqual("2026-12-30", event["event_date"])
        self.assertEqual("水", event["weekday"])
        self.assertEqual("19:00", event["start_time"])
        self.assertEqual("21:00", event["end_time"])
        self.assertEqual("印西市立西の原中学校会場", event["venue"])
        self.assertEqual("千葉県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertIsNone(event["fee"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual("https://www.instagram.com/p/DguPFQ-Byla/", event["source_url"])
        self.assertEqual("2026-12-29", event["review_due_at"])
        self.assertIn("12月の稽古納め", event["raw_note"])
        self.assertIn("誰でも参加可能", event["raw_note"])

    def test_sempuu_platinum_event_is_valid_and_listed_as_renseikai(
        self,
    ) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "sempuu")
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "sempuu"
        ]

        self.assertEqual("Sempuu 旋風", organization.name)
        self.assertEqual("静岡県", organization.area)
        self.assertEqual("https://www.sempuu.net/", organization.website_url)
        self.assertEqual("official_site", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("unknown", organization.event_type)
        self.assertEqual("unknown", organization.default_participation_type)
        self.assertIsNone(organization.default_application_required)
        self.assertEqual(16, len(events))

        event = next(
            event
            for event in events
            if event["event_id"] == "sempuu-20261012-0900-8fabdfff"
        )
        self.assertEqual(
            "sempuu-20261012-0900-8fabdfff",
            event["event_id"],
        )
        self.assertEqual("旋風プラクティスマッチ platinum", event["title"])
        self.assertEqual("adult_renseikai", event["event_type"])
        self.assertEqual("2026-10-12", event["event_date"])
        self.assertEqual("月", event["weekday"])
        self.assertEqual("09:00", event["start_time"])
        self.assertEqual("12:30", event["end_time"])
        self.assertEqual("浜北武道館（中瀬）", event["venue"])
        self.assertEqual("静岡県", event["area"])
        self.assertEqual("浜松市浜北区中瀬1215-1", event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("1,500円／チーム、500円／人", event["fee"])
        self.assertTrue(event["application_required"])
        self.assertEqual("registration_required", event["participation_type"])
        self.assertEqual("official_site", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual(
            "https://www.sempuu.net/platinum",
            event["source_url"],
        )
        self.assertEqual("2026-09-24T11:31:16+09:00", event["verified_at"])
        self.assertEqual("2026-10-11", event["review_due_at"])
        self.assertIn("8:00開場・アップ", event["raw_note"])
        self.assertIn("2人以上で参加可", event["raw_note"])
        self.assertIn("個人参加可", event["raw_note"])
        self.assertIn("概ね40歳以上", event["raw_note"])
        self.assertIn("bluered12@sempuu.net", event["raw_note"])

        self.assertEqual(events, select_events(events, "all"))
        self.assertEqual(12, len(select_events(events, "keiko")))
        self.assertEqual(4, len(select_events(events, "renseikai")))
        self.assertIn(event, select_events(events, "renseikai"))

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>Sempuu 旋風</h3>", index_html)

    def test_seijukai_october_events_are_valid_and_listed(self) -> None:
        organizations = load_organizations()
        organization = find_organization(
            organizations,
            "seijukai_sato_dojo",
        )
        self.assertEqual("誠寿会 佐藤道場", organization.name)
        self.assertEqual("埼玉県", organization.area)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual("anyone", organization.default_participation_type)
        self.assertIsNone(organization.default_application_required)

        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "seijukai_sato_dojo"
        ]
        self.assertEqual(7, len(events))
        expected = {
            "2026-10-11": (
                "seijukai_sato_dojo-20261011-1700-3e97f2ec",
                "日",
                "17:00",
                "大宮武道館",
                "2026-10-10",
            ),
            "2026-10-17": (
                "seijukai_sato_dojo-20261017-1700-e8073fd1",
                "土",
                "17:00",
                "岩槻文化公園",
                "2026-10-16",
            ),
            "2026-10-31": (
                "seijukai_sato_dojo-20261031-1500-857f758d",
                "土",
                "15:00",
                "大宮武道館",
                "2026-10-30",
            ),
            "2026-11-08": (
                "seijukai_sato_dojo-20261108-1000-f56bc96e",
                "日",
                "10:00",
                None,
                "2026-11-07",
            ),
            "2026-11-15": (
                "seijukai_sato_dojo-20261115-1100-a359e038",
                "日",
                "11:00",
                "大宮体育館",
                "2026-11-14",
            ),
            "2026-11-21": (
                "seijukai_sato_dojo-20261121-1500-fa205969",
                "土",
                "15:00",
                "岩槻文化公園",
                "2026-11-20",
            ),
            "2026-11-28": (
                "seijukai_sato_dojo-20261128-1500-df51624a",
                "土",
                "15:00",
                "大宮体育館",
                "2026-11-27",
            ),
        }

        for event in events:
            event_id, weekday, start_time, venue, review_due_at = expected[
                event["event_date"]
            ]
            self.assertEqual(event_id, event["event_id"])
            self.assertEqual("誠寿会 佐藤道場", event["organization_name"])
            self.assertEqual("誠寿会 稽古", event["title"])
            self.assertEqual(weekday, event["weekday"])
            self.assertEqual(start_time, event["start_time"])
            self.assertIsNone(event["end_time"])
            self.assertEqual(venue, event["venue"])
            self.assertEqual("埼玉県", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertIsNone(event["fee"])
            self.assertIsNone(event["application_required"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("sns", event["source_type"])
            if event["event_date"] < "2026-11-01":
                self.assertEqual(
                    "https://www.instagram.com/p/Dd6UaNlJFpL/",
                    event["source_url"],
                )
                self.assertEqual("2026-10-01T09:17:00+09:00", event["verified_at"])
                self.assertIn("#誰でも", event["raw_note"])
            else:
                self.assertEqual(
                    "https://www.instagram.com/p/De4coKOB1Sc/",
                    event["source_url"],
                )
                self.assertEqual("2026-10-26T11:08:03+09:00", event["verified_at"])
                self.assertIn("誰でも参加OK", event["raw_note"])
            self.assertEqual(review_due_at, event["review_due_at"])

        november_events = [
            event for event in events if event["event_date"].startswith("2026-11-")
        ]
        self.assertEqual(4, len(november_events))
        for event in november_events:
            self.assertEqual(
                "https://www.instagram.com/p/De4coKOB1Sc/",
                event["source_url"],
            )
            self.assertEqual("2026-10-26T11:08:03+09:00", event["verified_at"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertIsNone(event["application_required"])
        self.assertIn(
            "11月8日は会場をDMで案内",
            next(event["raw_note"] for event in november_events if event["event_date"] == "2026-11-08"),
        )

    def test_ruroken_november_event_is_valid(self) -> None:
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "ruroken"
        ]
        self.assertEqual(3, len(events))
        event = next(event for event in events if event["event_date"] == "2026-11-03")

        self.assertEqual("ruroken-20261103-0915-b7f60b3a", event["event_id"])
        self.assertEqual("流浪剣", event["organization_name"])
        self.assertEqual("2026年11月 稽古会", event["title"])
        self.assertEqual("火", event["weekday"])
        self.assertEqual("09:15", event["start_time"])
        self.assertEqual("11:45", event["end_time"])
        self.assertEqual("ひかりスポーツセンター", event["venue"])
        self.assertEqual("東京都", event["area"])
        self.assertEqual("東京都昭島市中神町1-17-1", event["address"])
        self.assertEqual("JR青梅線 東中神駅から徒歩5分。駐車場あり。", event["access"])
        self.assertIsNone(event["fee"])
        self.assertFalse(event["application_required"])
        self.assertEqual("contact_required", event["participation_type"])
        self.assertEqual("https://www.instagram.com/p/DeyyT_bt78V/", event["source_url"])
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-10-26T11:08:03+09:00", event["verified_at"])
        self.assertEqual("2026-11-02", event["review_due_at"])
        self.assertIn("9:00集合", event["raw_note"])
        self.assertIn("参加・見学とも可能", event["raw_note"])
        self.assertIn("参加費は公式情報で確認できない", event["raw_note"])

        december_event = next(
            event for event in events if event["event_date"] == "2026-12-13"
        )
        self.assertEqual("ruroken-20261213-1145-85dee46d", december_event["event_id"])
        self.assertEqual("2026年12月 稽古会", december_event["title"])
        self.assertEqual("日", december_event["weekday"])
        self.assertEqual("11:45", december_event["start_time"])
        self.assertEqual("13:45", december_event["end_time"])
        self.assertEqual("小平市民総合体育館", december_event["venue"])
        self.assertEqual("東京都", december_event["area"])
        self.assertEqual("東京都小平市津田1-1-1", december_event["address"])
        self.assertEqual(
            "西武国分寺線 鷹の台駅徒歩3分、駐車場あり",
            december_event["access"],
        )
        self.assertIsNone(december_event["fee"])
        self.assertFalse(december_event["application_required"])
        self.assertEqual("contact_required", december_event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/Df_NqZeRL7l/",
            december_event["source_url"],
        )
        self.assertEqual("2026-11-21T13:59:07+09:00", december_event["verified_at"])
        self.assertEqual("2026-12-12", december_event["review_due_at"])
        self.assertIn("参加・見学可", december_event["raw_note"])
        self.assertIn("11時30分集合", december_event["raw_note"])
        self.assertIn("参加費は公式投稿本文に記載なし", december_event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>誠寿会 佐藤道場</h3>", index_html)

    def test_sempuu_october_and_november_events_are_valid(self) -> None:
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "sempuu"
            and event["event_id"]
            not in {
                "sempuu-20261012-0900-8fabdfff",
                "sempuu-20270111-0900-4ead9ac9",
                "sempuu-20261231-1700-26021ee6",
            }
            and not event["title"].startswith("風鈴")
        ]

        self.assertEqual(5, len(events))
        expected = {
            "sempuu-20261004-1330-5fc1315e": (
                "旋風稽古会　旋Tsumuji １０月",
                "2026-10-04",
                "13:30",
                "15:30",
                "open_keiko",
                None,
                "2026-10-03",
            ),
            "sempuu-20261004-1700-5fb75477": (
                "練習試合　竜巻Tartsumaki 10月",
                "2026-10-04",
                "17:00",
                "19:00",
                "adult_renseikai",
                None,
                "2026-10-03",
            ),
            "sempuu-20261010-1000-752daccf": (
                "審査向稽古会　風Kaze",
                "2026-10-10",
                "10:00",
                "12:00",
                "open_keiko",
                None,
                "2026-10-09",
            ),
            "sempuu-20261122-1330-d901a80f": (
                "旋風稽古会　旋Tsumuji １１月",
                "2026-11-22",
                "13:30",
                "15:30",
                "open_keiko",
                None,
                "2026-11-21",
            ),
            "sempuu-20261122-1700-02200314": (
                "練習試合　竜巻Tartsumaki 11月",
                "2026-11-22",
                "17:00",
                "19:00",
                "adult_renseikai",
                None,
                "2026-11-21",
            ),
        }

        for event in events:
            with self.subTest(event_id=event["event_id"]):
                (
                    title,
                    event_date,
                    start_time,
                    end_time,
                    event_type,
                    access,
                    review_due_at,
                ) = expected[event["event_id"]]
                self.assertEqual("Sempuu 旋風", event["organization_name"])
                self.assertEqual(title, event["title"])
                self.assertEqual(event_date, event["event_date"])
                self.assertEqual(start_time, event["start_time"])
                self.assertEqual(end_time, event["end_time"])
                self.assertEqual(event_type, event["event_type"])
                self.assertEqual("浜北武道館（中瀬）", event["venue"])
                self.assertEqual("静岡県", event["area"])
                self.assertIsNone(event["address"])
                self.assertEqual(access, event["access"])
                self.assertEqual("500円", event["fee"])
                self.assertFalse(event["application_required"])
                self.assertEqual("anyone", event["participation_type"])
                self.assertEqual(
                    "https://www.sempuu.net/events-1",
                    event["source_url"],
                )
                self.assertEqual("official_site", event["source_type"])
                self.assertEqual("manual", event["update_mode"])
                self.assertEqual("active", event["status"])
                self.assertEqual(
                    "2026-09-28T10:08:18+09:00",
                    event["verified_at"],
                )
                self.assertEqual(review_due_at, event["review_due_at"])

    def test_sempuu_furin_november_events_are_valid_and_listed_as_keiko(
        self,
    ) -> None:
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "sempuu"
            and event["title"] == "風鈴Furin🎐"
        ]
        expected = {
            "2026-11-02": ("月", "sempuu-20261102-0900-be7acac7"),
            "2026-11-04": ("水", "sempuu-20261104-0900-4fd9aab1"),
            "2026-11-09": ("月", "sempuu-20261109-0900-135acc52"),
            "2026-11-11": ("水", "sempuu-20261111-0900-7e2d139e"),
            "2026-11-16": ("月", "sempuu-20261116-0900-2f9d8f87"),
            "2026-11-18": ("水", "sempuu-20261118-0900-01fa9fd3"),
            "2026-11-25": ("水", "sempuu-20261125-0900-32c287a0"),
            "2026-11-30": ("月", "sempuu-20261130-0900-8a6968ff"),
        }

        self.assertEqual(set(expected), {event["event_date"] for event in events})
        self.assertEqual(8, len(events))
        for event in events:
            with self.subTest(event_id=event["event_id"]):
                weekday, event_id = expected[event["event_date"]]
                self.assertEqual(event_id, event["event_id"])
                self.assertEqual("Sempuu 旋風", event["organization_name"])
                self.assertEqual(weekday, event["weekday"])
                self.assertEqual("09:00", event["start_time"])
                self.assertEqual("11:00", event["end_time"])
                self.assertEqual("open_keiko", event["event_type"])
                self.assertEqual(
                    "浜北武道館（浜松市浜名区中瀬）",
                    event["venue"],
                )
                self.assertEqual("静岡県", event["area"])
                self.assertIsNone(event["address"])
                self.assertEqual(
                    "新東名浜松浜北インター下車3分",
                    event["access"],
                )
                self.assertEqual("500円", event["fee"])
                self.assertFalse(event["application_required"])
                self.assertEqual("anyone", event["participation_type"])
                self.assertEqual(
                    "https://www.sempuu.net/events-1",
                    event["source_url"],
                )
                self.assertEqual("official_site", event["source_type"])
                self.assertEqual("manual", event["update_mode"])
                self.assertEqual("active", event["status"])
                self.assertEqual(
                    "2026-10-21T09:34:31+09:00",
                    event["verified_at"],
                )
                self.assertEqual("2026-11-01", event["review_due_at"])
                self.assertIn("公式Instagram投稿", event["raw_note"])
                self.assertIn("どなたでも参加可能", event["raw_note"])
                self.assertIn("日本剣道形", event["raw_note"])

        self.assertEqual(events, select_events(events, "all"))
        self.assertEqual(events, select_events(events, "keiko"))
        self.assertEqual([], select_events(events, "renseikai"))

    def test_sempuu_january_2027_practice_match_is_valid(self) -> None:
        events = [
            event
            for event in load_manual_events()
            if event["event_id"] == "sempuu-20270111-0900-4ead9ac9"
        ]

        self.assertEqual(1, len(events))
        event = events[0]
        self.assertEqual("Sempuu 旋風", event["organization_name"])
        self.assertEqual("第3回旋風プラクティスマッチ", event["title"])
        self.assertEqual("adult_renseikai", event["event_type"])
        self.assertEqual("2027-01-11", event["event_date"])
        self.assertEqual("月", event["weekday"])
        self.assertEqual("09:00", event["start_time"])
        self.assertEqual("12:30", event["end_time"])
        self.assertEqual("浜北武道館（中瀬）", event["venue"])
        self.assertEqual("静岡県", event["area"])
        self.assertIsNone(event["address"])
        self.assertEqual(
            "新東名 浜松浜北インター下車3分。近くにコンビニあり。",
            event["access"],
        )
        self.assertEqual("1,500円／チーム、500円／人", event["fee"])
        self.assertTrue(event["application_required"])
        self.assertEqual("registration_required", event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DeGgoJCzvWx/",
            event["source_url"],
        )
        self.assertEqual("official_site", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-10-06T10:36:08+09:00", event["verified_at"])
        self.assertEqual("2027-01-10", event["review_due_at"])
        self.assertIn("8:00開場・8:15受付・アップ", event["raw_note"])
        self.assertIn("2人以上でチーム参加可", event["raw_note"])
        self.assertIn("個人参加可", event["raw_note"])
        self.assertIn("18歳以上・高3生可", event["raw_note"])
        self.assertIn("審判・時計は参加者で担当", event["raw_note"])
        self.assertIn("Instagram DM", event["raw_note"])

        self.assertEqual([event], select_events(events, "renseikai"))
        self.assertEqual([], select_events(events, "keiko"))

    def test_sempuu_year_end_keiko_is_valid_and_listed_as_keiko(self) -> None:
        organization = find_organization(load_organizations(), "sempuu")
        self.assertEqual("Sempuu 旋風", organization.name)
        self.assertEqual("静岡県", organization.area)
        self.assertEqual("https://www.sempuu.net/", organization.website_url)

        events = [
            event
            for event in load_manual_events()
            if event["event_id"] == "sempuu-20261231-1700-26021ee6"
        ]
        self.assertEqual(1, len(events))
        event = events[0]
        self.assertEqual("旋風 稽古納め", event["title"])
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual("2026-12-31", event["event_date"])
        self.assertEqual("木", event["weekday"])
        self.assertEqual("17:00", event["start_time"])
        self.assertEqual("18:00", event["end_time"])
        self.assertEqual("浜北武道館（中瀬）", event["venue"])
        self.assertEqual("静岡県", event["area"])
        self.assertEqual(
            "〒434-0024 静岡県浜松市浜名区竜南26",
            event["address"],
        )
        self.assertIsNone(event["access"])
        self.assertEqual("無料", event["fee"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual(
            "https://www.instagram.com/p/DhZAjVmTbSW/",
            event["source_url"],
        )
        self.assertEqual("official_site", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-12-27T10:19:24+09:00", event["verified_at"])
        self.assertEqual("2026-12-30", event["review_due_at"])
        self.assertIn("どなたでも参加可", event["raw_note"])
        self.assertIn("会場住所は浜松市公式の浜北武道館案内で確認", event["raw_note"])

        self.assertEqual([event], select_events(events, "keiko"))
        self.assertEqual([], select_events(events, "renseikai"))

    def test_oyaji_renseikai_event_is_valid_and_listed_as_renseikai(
        self,
    ) -> None:
        organizations = load_organizations()
        organization = find_organization(
            organizations,
            "oyaji_no_kendo_renseikai",
        )
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "oyaji_no_kendo_renseikai"
        ]

        self.assertEqual("親父ノ剣道錬成会", organization.name)
        self.assertEqual("愛知県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/oyaji_no_kendo_renseikai/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("adult_renseikai", organization.event_type)
        self.assertEqual("unknown", organization.default_participation_type)
        self.assertIsNone(organization.default_application_required)
        self.assertEqual(3, len(events))

        event = events[0]
        self.assertEqual(
            "oyaji_no_kendo_renseikai-20261123-0900-2bfe3bcc",
            event["event_id"],
        )
        self.assertEqual("親父ノ剣道錬成会24", event["title"])
        self.assertEqual("adult_renseikai", event["event_type"])
        self.assertEqual("2026-11-23", event["event_date"])
        self.assertEqual("月", event["weekday"])
        self.assertEqual("09:00", event["start_time"])
        self.assertEqual("12:30", event["end_time"])
        self.assertEqual(
            "愛知県 蒲郡市民体育センター 武道館3F 剣道場（蒲郡武道館）",
            event["venue"],
        )
        self.assertEqual("愛知県", event["area"])
        self.assertEqual("愛知県蒲郡市緑町3-69", event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual(
            "1チーム1,500円（1人500円計算）、個人参加・合同枠は1人ワンコイン",
            event["fee"],
        )
        self.assertTrue(event["application_required"])
        self.assertEqual(
            "registration_required",
            event["participation_type"],
        )
        self.assertEqual(
            "https://www.instagram.com/p/DdqsC7rEu-d/?img_index=2",
            event["source_url"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-09-25T07:00:01+09:00", event["verified_at"])
        self.assertEqual("2026-11-22", event["review_due_at"])
        self.assertIn("3人制団体戦", event["raw_note"])
        self.assertIn("個人参加・合同枠あり", event["raw_note"])
        self.assertIn("naokickboxing@gmail.com", event["raw_note"])
        self.assertIn("申込締切10月23日", event["raw_note"])

        added = events[1]
        self.assertEqual(
            "oyaji_no_kendo_renseikai-20261129-0900-8019c327",
            added["event_id"],
        )
        self.assertEqual("親父ノ剣道錬成会25", added["title"])
        self.assertEqual("2026-11-29", added["event_date"])
        self.assertEqual("日", added["weekday"])
        self.assertEqual("adult_renseikai", added["event_type"])
        self.assertEqual("09:00", added["start_time"])
        self.assertEqual("12:30", added["end_time"])
        self.assertTrue(added["application_required"])
        self.assertEqual("registration_required", added["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/Dd6Yy3FyLrQ/",
            added["source_url"],
        )
        self.assertEqual("2026-10-01T06:45:28+09:00", added["verified_at"])
        self.assertEqual("2026-10-30", added["review_due_at"])
        self.assertIn("5人制団体戦", added["raw_note"])
        self.assertIn("締切10月31日", added["raw_note"])

        current = events[2]
        self.assertEqual(
            "oyaji_no_kendo_renseikai-20270131-0900-b1f4ba10",
            current["event_id"],
        )
        self.assertEqual("親父ノ剣道錬成会26", current["title"])
        self.assertEqual("2027-01-31", current["event_date"])
        self.assertEqual("日", current["weekday"])
        self.assertEqual("09:00", current["start_time"])
        self.assertEqual("12:30", current["end_time"])
        self.assertEqual(
            "蒲郡市民体育センター 武道館3F 剣道場（蒲郡武道館）",
            current["venue"],
        )
        self.assertEqual("愛知県", current["area"])
        self.assertEqual("愛知県蒲郡市緑町3-69", current["address"])
        self.assertIsNone(current["access"])
        self.assertEqual(
            "1チーム2,500円（1人500円計算）、個人参加・合同枠は1人ワンコイン（メール相談）",
            current["fee"],
        )
        self.assertTrue(current["application_required"])
        self.assertEqual("registration_required", current["participation_type"])
        self.assertEqual("https://www.instagram.com/p/DgpVXvWsH5w/", current["source_url"])
        self.assertEqual("2026-12-24", current["review_due_at"])
        self.assertIn("5人制団体戦", current["raw_note"])
        self.assertIn("申込締切は2026年12月25日", current["raw_note"])

        self.assertEqual(events, select_events(events, "all"))
        self.assertEqual([], select_events(events, "keiko"))
        self.assertEqual(events, select_events(events, "renseikai"))

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>親父ノ剣道錬成会</h3>", index_html)

    def test_yuyukai_october_events_are_valid_and_linked_to_organization(
        self,
    ) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "yuyukai_kendo")
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "yuyukai_kendo"
        ]

        self.assertEqual("悠友会 剣道サークル", organization.name)
        self.assertEqual("大阪府", organization.area)
        self.assertEqual(
            "https://www.instagram.com/yuyukai_kendo/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual(
            "contact_required",
            organization.default_participation_type,
        )
        self.assertFalse(organization.default_application_required)

        self.assertEqual(6, len(events))
        self.assertEqual(
            [
                "2026-10-10",
                "2026-10-18",
                "2026-10-25",
                "2026-12-05",
                "2026-12-12",
                "2026-12-20",
            ],
            [event["event_date"] for event in events],
        )

        expected = {
            "2026-10-10": {
                "event_id": "yuyukai_kendo-20261010-1830-a21b3ef4",
                "weekday": "土",
                "venue": "初芝体育館 第二体育室",
                "review_due_at": "2026-10-09",
            },
            "2026-10-18": {
                "event_id": "yuyukai_kendo-20261018-1830-a42e6863",
                "weekday": "日",
                "venue": "金岡公園体育館 小体育室",
                "review_due_at": "2026-10-17",
            },
            "2026-10-25": {
                "event_id": "yuyukai_kendo-20261025-1830-7f179437",
                "weekday": "日",
                "venue": "金岡公園体育館 小体育室",
                "review_due_at": "2026-10-24",
            },
            "2026-12-05": {
                "event_id": "yuyukai_kendo-20261205-1830-4ac6ab4a",
                "weekday": "土",
                "venue": "金岡公園体育館 小体育室",
                "review_due_at": "2026-12-04",
            },
            "2026-12-12": {
                "event_id": "yuyukai_kendo-20261212-1830-b36a0228",
                "weekday": "土",
                "venue": "金岡公園体育館 小体育室",
                "review_due_at": "2026-12-11",
            },
            "2026-12-20": {
                "event_id": "yuyukai_kendo-20261220-1830-83bc458a",
                "weekday": "日",
                "venue": "金岡公園体育館 小体育室",
                "review_due_at": "2026-12-19",
            },
        }

        for event in events:
            details = expected[event["event_date"]]
            self.assertEqual(details["event_id"], event["event_id"])
            self.assertEqual("悠友会 剣道サークル", event["organization_name"])
            self.assertEqual("悠友会 稽古会", event["title"])
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual(details["weekday"], event["weekday"])
            self.assertEqual("18:30", event["start_time"])
            self.assertEqual("20:00", event["end_time"])
            self.assertEqual(details["venue"], event["venue"])
            self.assertEqual("大阪府", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual("500円", event["fee"])
            self.assertFalse(event["application_required"])
            self.assertEqual("contact_required", event["participation_type"])
            expected_source_url = (
                "https://www.instagram.com/p/DgQojU3zGwA/"
                if event["event_date"] >= "2026-12-01"
                else "https://www.instagram.com/p/Dd7jpUCzjPr/"
            )
            self.assertEqual(expected_source_url, event["source_url"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            expected_verified_at = (
                "2026-11-30T11:06:52+09:00"
                if event["event_date"] >= "2026-12-01"
                else "2026-10-06T10:07:14+09:00"
            )
            self.assertEqual(expected_verified_at, event["verified_at"])
            self.assertEqual(details["review_due_at"], event["review_due_at"])
            if event["event_date"] >= "2026-12-01":
                self.assertIn("経験者・リバ剣歓迎", event["raw_note"])
                self.assertIn("参加希望者は公式InstagramへDM", event["raw_note"])
            else:
                self.assertIn("経験者・リバ剣、大歓迎", event["raw_note"])
                self.assertIn("参加希望の方はDMまでお気軽にどうぞ", event["raw_note"])
                self.assertIn("申込必須の明記はなく", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>悠友会 剣道サークル</h3>", index_html)

    def test_shinmei_kendoteam_event_is_valid_and_linked_to_organization(
        self,
    ) -> None:
        organizations = load_organizations()
        organization = find_organization(
            organizations,
            "shinmei_kendoteam",
        )
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "shinmei_kendoteam"
        ]

        self.assertEqual("振鳴剣道部", organization.name)
        self.assertEqual("群馬県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/shinmei_kendoteam/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual("anyone", organization.default_participation_type)
        self.assertFalse(organization.default_application_required)
        self.assertEqual(2, len(events))

        event = events[0]
        self.assertEqual(
            "shinmei_kendoteam-20261107-0930-f60d1c3f",
            event["event_id"],
        )
        self.assertEqual("振鳴剣道部", event["organization_name"])
        self.assertEqual("振鳴剣道部 稽古", event["title"])
        self.assertEqual("2026-11-07", event["event_date"])
        self.assertEqual("土", event["weekday"])
        self.assertEqual("09:30", event["start_time"])
        self.assertEqual("12:30", event["end_time"])
        self.assertEqual("赤堀剣道場", event["venue"])
        self.assertEqual("群馬県", event["area"])
        self.assertEqual(
            "〒379-2204 群馬県伊勢崎市西久保町1丁目64",
            event["address"],
        )
        self.assertIsNone(event["access"])
        self.assertEqual(
            "稽古参加費無料（体育館使用料を参加人数で割る形）",
            event["fee"],
        )
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual(
            "https://www.instagram.com/shinmei_kendoteam/",
            event["source_url"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-10-14T15:11:12+09:00", event["verified_at"])
        self.assertEqual("2026-11-06", event["review_due_at"])
        self.assertIn("対象は社会人剣道家", event["raw_note"])
        self.assertIn("飛び入り参加OK", event["raw_note"])
        self.assertIn("出稽古OK", event["raw_note"])
        self.assertIn("途中参加・途中帰宅OK", event["raw_note"])
        self.assertIn("一本勝負・試合稽古", event["raw_note"])

        event = next(
            event
            for event in events
            if event["event_date"] == "2026-12-20"
        )
        self.assertEqual(
            "shinmei_kendoteam-20261220-1000-03fc3be5",
            event["event_id"],
        )
        self.assertEqual("振鳴剣道部 稽古", event["title"])
        self.assertEqual("2026-12-20", event["event_date"])
        self.assertEqual("日", event["weekday"])
        self.assertEqual("10:00", event["start_time"])
        self.assertEqual("12:30", event["end_time"])
        self.assertEqual("アイオーしんきん伊勢崎アリーナ", event["venue"])
        self.assertEqual("群馬県", event["area"])
        self.assertEqual("群馬県伊勢崎市西町93-93", event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("体育館利用料を参加者で割り勘", event["fee"])
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual(
            "https://www.instagram.com/p/Df3BXF1TKoK/",
            event["source_url"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-11-18T10:27:32+09:00", event["verified_at"])
        self.assertEqual("2026-12-19", event["review_due_at"])
        self.assertIn("途中参加・途中帰宅可", event["raw_note"])
        self.assertIn("初参加歓迎", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>振鳴剣道部</h3>", index_html)

    def test_november_2026_instagram_events_are_valid(self) -> None:
        expected = {
            "kizunakai-20261127-2000-b5b5ae78": {
                "organization_id": "kizunakai",
                "organization_name": "絆剱会",
                "event_type": "open_keiko",
                "title": "絆剱会ゆる稽古会",
                "event_date": "2026-11-27",
                "weekday": "金",
                "start_time": "20:00",
                "end_time": "22:00",
                "venue": "坂戸市 千代田地域交流センター",
                "area": "埼玉県",
                "address": None,
                "access": None,
                "fee": "一般200円／大学生以下100円",
                "participation_type": "anyone",
                "application_required": False,
                "source_url": "https://www.instagram.com/p/Dfb8NxXtxmn/",
                "review_due_at": "2026-11-26",
            },
            "hagakurey-20261206-1500-58e70c81": {
                "organization_id": "hagakurey",
                "organization_name": "HAGAKUREY",
                "event_type": "open_keiko",
                "title": "Over40稽古会",
                "event_date": "2026-12-06",
                "weekday": "日",
                "start_time": "15:00",
                "end_time": "18:00",
                "venue": "墨田区総合体育館",
                "area": "東京都",
                "address": None,
                "access": None,
                "fee": "学生無料",
                "participation_type": "anyone",
                "application_required": False,
                "source_url": "https://www.instagram.com/p/DgNdSHOTDeT/",
                "review_due_at": "2026-12-05",
            },
            "kenen-20261115-1530-71aaba0b": {
                "organization_id": "kenen",
                "organization_name": "剣縁",
                "event_type": "open_keiko",
                "title": "剣縁の集い 第4回",
                "event_date": "2026-11-15",
                "weekday": "日",
                "start_time": "15:30",
                "end_time": "16:30",
                "venue": "東京・渋谷区スポーツセンター 第1武道場",
                "area": "東京都",
                "address": "東京都渋谷区西原1-40-18",
                "access": "京王新線「幡ヶ谷駅」南口から徒歩約6分、小田急線「代々木上原駅」から徒歩約15分",
                "fee": "1,000円（税込）／名",
                "participation_type": "registration_required",
                "application_required": True,
                "source_url": "https://kenen.jp/event/ken-en-no-tsudoi-4",
                "review_due_at": "2026-11-14",
            },
        }

        events = {
            event["event_id"]: event
            for event in load_manual_events()
            if event["event_id"] in expected
        }
        self.assertEqual(set(expected), set(events))

        for event_id, values in expected.items():
            event = events[event_id]
            with self.subTest(event_id=event_id):
                for field, value in values.items():
                    self.assertEqual(value, event[field])
                self.assertEqual("manual", event["update_mode"])
                self.assertEqual("active", event["status"])

    def test_hagakurey_womens_match_december_2026_image_event_is_valid(self) -> None:
        event = next(
            event
            for event in load_manual_events()
            if event["event_id"] == "hagakurey-20261212-1500-ecbb8e94"
        )

        self.assertEqual("hagakurey", event["organization_id"])
        self.assertEqual("HAGAKUREY", event["organization_name"])
        self.assertEqual("adult_renseikai", event["event_type"])
        self.assertEqual("女子練習試合＆男子練習試合", event["title"])
        self.assertEqual("2026-12-12", event["event_date"])
        self.assertEqual("土", event["weekday"])
        self.assertEqual("15:00", event["start_time"])
        self.assertEqual("18:00", event["end_time"])
        self.assertEqual("渋谷区スポーツセンター", event["venue"])
        self.assertEqual("東京都", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("学生無料", event["fee"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual(
            "https://www.instagram.com/p/DgNdSHOTDeT/",
            event["source_url"],
        )
        self.assertEqual("2026-12-11", event["review_due_at"])

    def test_cleanroad_november_2026_image_event_is_valid(self) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "cleanroad")
        event = next(
            event
            for event in load_manual_events()
            if event["event_id"] == "cleanroad-20261128-1000-28ccab38"
        )

        self.assertEqual("クリーンロード", organization.name)
        self.assertEqual("山形県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/cleanroad_3556/",
            organization.website_url,
        )
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual("第一回 Clean Road 稽古会", event["title"])
        self.assertEqual("2026-11-28", event["event_date"])
        self.assertEqual("土", event["weekday"])
        self.assertEqual("10:00", event["start_time"])
        self.assertEqual("12:00", event["end_time"])
        self.assertEqual("マルミチ本社敷地内", event["venue"])
        self.assertEqual("山形県", event["area"])
        self.assertEqual(
            "山形県東田川郡庄内町西袋駅前64-2",
            event["address"],
        )
        self.assertIsNone(event["access"])
        self.assertIsNone(event["fee"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual(
            "https://www.instagram.com/p/DfyaYmETTxY/",
            event["source_url"],
        )
        self.assertEqual("2026-11-27", event["review_due_at"])

    def test_hashigokai_january_2027_image_event_is_valid(self) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "hashigokai")
        event = next(
            event
            for event in load_manual_events()
            if event["event_id"] == "hashigokai-20270103-1000-eb75dacd"
        )

        self.assertEqual("覇志伍会", organization.name)
        self.assertEqual("兵庫県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/hashigokai_kendo/",
            organization.website_url,
        )
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual("覇志伍会 新年合同稽古会", event["title"])
        self.assertEqual("2027-01-03", event["event_date"])
        self.assertEqual("日", event["weekday"])
        self.assertEqual("10:00", event["start_time"])
        self.assertEqual("12:00", event["end_time"])
        self.assertEqual("須磨友が丘高等学校 体育館2階", event["venue"])
        self.assertEqual("兵庫県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertIsNone(event["fee"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual(
            "https://www.instagram.com/p/Dfziw2wyoaK/",
            event["source_url"],
        )
        self.assertEqual("2027-01-02", event["review_due_at"])

    def test_kizunakai_december_events_are_valid(self) -> None:
        source_url = "https://www.instagram.com/p/DgQ4v5jTE99/"
        events = [
            event
            for event in load_manual_events()
            if event["source_url"] == source_url
        ]
        expected = {
            "2026-12-11": (
                "19:00",
                "21:30",
                "名細市民センター",
                "絆剱会 ゆる稽古会",
                "2026-12-10",
            ),
            "2026-12-28": (
                "19:00",
                "22:00",
                "中央地域交流センター",
                "絆剱会2026 稽古納め",
                "2026-12-27",
            ),
        }
        self.assertEqual(2, len(events))
        by_date = {event["event_date"]: event for event in events}
        self.assertEqual(list(expected), list(by_date))
        for event_date, (start, end, venue, title, review_due) in expected.items():
            event = by_date[event_date]
            self.assertEqual("kizunakai", event["organization_id"])
            self.assertEqual("絆剱会", event["organization_name"])
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual(title, event["title"])
            self.assertEqual(start, event["start_time"])
            self.assertEqual(end, event["end_time"])
            self.assertEqual(venue, event["venue"])
            self.assertEqual("埼玉県", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertEqual("一般200円／大学生以下100円", event["fee"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual(source_url, event["source_url"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            self.assertEqual("2026-11-30T11:06:52+09:00", event["verified_at"])
            self.assertEqual(review_due, event["review_due_at"])
            self.assertIn("参加自由", event["raw_note"])

    def test_hagakurey_december_weeknight_events_are_valid(self) -> None:
        source_url = "https://www.instagram.com/p/DgPHVy7zbZS/"
        expected_dates = [
            "2026-12-01",
            "2026-12-02",
            "2026-12-03",
            "2026-12-04",
            "2026-12-08",
            "2026-12-09",
            "2026-12-10",
            "2026-12-11",
            "2026-12-14",
            "2026-12-15",
            "2026-12-17",
            "2026-12-18",
            "2026-12-22",
            "2026-12-23",
            "2026-12-24",
            "2026-12-28",
        ]
        events = [
            event
            for event in load_manual_events()
            if event["source_url"] == source_url
            and event["organization_id"] == "hagakurey"
            and event["title"] == "HAGAKUREY 12月平日夜練"
        ]
        self.assertEqual(16, len(events))
        self.assertEqual(expected_dates, [event["event_date"] for event in events])
        for event in events:
            self.assertEqual("hagakurey", event["organization_id"])
            self.assertEqual("HAGAKUREY", event["organization_name"])
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual("21:00", event["start_time"])
            self.assertEqual("22:30", event["end_time"])
            self.assertEqual("墨田区総合体育館", event["venue"])
            self.assertEqual("東京都", event["area"])
            self.assertIsNone(event["address"])
            self.assertIsNone(event["access"])
            self.assertIsNone(event["fee"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual(source_url, event["source_url"])
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            self.assertEqual("2026-11-30T11:06:52+09:00", event["verified_at"])
            self.assertEqual(
                (date.fromisoformat(event["event_date"]) - timedelta(days=1)).isoformat(),
                event["review_due_at"],
            )
            self.assertIn("途中参加・退出自由", event["raw_note"])

    def test_yuki_shoubukan_event_is_valid_and_listed(self) -> None:
        organization = find_organization(load_organizations(), "yuki_shoubukan")
        self.assertEqual("結城尚武館", organization.name)
        self.assertEqual("茨城県", organization.area)
        self.assertEqual("manual", organization.scraper_type)
        event = next(
            event for event in load_manual_events()
            if event["organization_id"] == "yuki_shoubukan"
        )
        self.assertEqual("2026-12-31", event["event_date"])
        self.assertEqual("結城尚武館 年越し稽古", event["title"])
        self.assertEqual("19:00", event["start_time"])
        self.assertEqual("21:00", event["end_time"])
        self.assertEqual("結城東中学校", event["venue"])
        self.assertEqual("無料", event["fee"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual("https://www.instagram.com/p/DgXgPwYo8ux/", event["source_url"])

    def test_njsf_tokyo_event_is_valid_and_listed(self) -> None:
        organization = find_organization(load_organizations(), "njsf_tokyo")
        self.assertEqual("新日本スポーツ連盟東京都連盟", organization.name)
        self.assertEqual("東京都", organization.area)
        self.assertEqual("federation_keiko", organization.event_type)
        event = next(
            event for event in load_manual_events()
            if event["organization_id"] == "njsf_tokyo"
        )
        self.assertEqual("2027-02-07", event["event_date"])
        self.assertEqual("剣道大会 錬成交流個人戦", event["title"])
        self.assertEqual("10:00", event["start_time"])
        self.assertIsNone(event["end_time"])
        self.assertEqual("東京武道館 第二武道場", event["venue"])
        self.assertEqual("東京都", event["area"])
        self.assertEqual("東京メトロ千代田線 綾瀬駅 徒歩5分", event["access"])
        self.assertEqual("一般1,800円／高校生1,500円", event["fee"])
        self.assertEqual("registration_required", event["participation_type"])
        self.assertTrue(event["application_required"])

    def test_mitamura_doujyo_recurring_keiko_is_valid_and_listed(self) -> None:
        organization = find_organization(load_organizations(), "mitamura_doujyo")
        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "mitamura_doujyo"
        ]
        expected_dates = [
            "2026-12-19",
            "2026-12-22",
            "2026-12-26",
            "2026-12-29",
            "2027-01-02",
            "2027-01-05",
            "2027-01-09",
            "2027-01-12",
            "2027-01-16",
        ]

        self.assertEqual("三田村道場", organization.name)
        self.assertEqual("神奈川県", organization.area)
        self.assertEqual(
            "https://www.instagram.com/mitamura_doujyo/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual("anyone", organization.default_participation_type)
        self.assertFalse(organization.default_application_required)
        self.assertEqual(expected_dates, [event["event_date"] for event in events])

        for event in events:
            self.assertEqual("三田村道場 稽古", event["title"])
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual("20:00", event["start_time"])
            self.assertEqual("21:00", event["end_time"])
            self.assertEqual("武山幼稚園", event["venue"])
            self.assertEqual("神奈川県", event["area"])
            self.assertEqual(
                "〒238-0311 神奈川県横須賀市太田和１丁目１２−１",
                event["address"],
            )
            self.assertIsNone(event["access"])
            self.assertIsNone(event["fee"])
            self.assertEqual("anyone", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual(
                "https://www.instagram.com/mitamura_doujyo/",
                event["source_url"],
            )
            self.assertEqual("sns", event["source_type"])
            self.assertEqual("manual", event["update_mode"])
            self.assertEqual("active", event["status"])
            self.assertEqual("2026-12-16T11:22:04+09:00", event["verified_at"])
            self.assertEqual("2027-01-15", event["review_due_at"])
            self.assertIn("出稽古大歓迎", event["raw_note"])
            self.assertIn("基本打ち", event["raw_note"])
            self.assertIn("一般は20:00〜21:00", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>三田村道場</h3>", index_html)

    def test_kusanan_kendo_open_keiko_has_official_details(self) -> None:
        organizations = load_organizations()
        organization = find_organization(organizations, "kusanan_kendo")
        self.assertEqual("草加南高校剣道部", organization.name)
        self.assertIsNone(organization.area)
        self.assertEqual(
            "https://www.instagram.com/kusanan_kendo/",
            organization.website_url,
        )
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual("anyone", organization.default_participation_type)
        self.assertFalse(organization.default_application_required)

        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "kusanan_kendo"
        ]
        self.assertEqual(1, len(events))
        event = events[0]
        self.assertEqual("kusanan_kendo-20261228-1000-b5e0a806", event["event_id"])
        self.assertEqual("草加南高校剣道部 オープン稽古会", event["title"])
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual("2026-12-28", event["event_date"])
        self.assertEqual("月", event["weekday"])
        self.assertEqual("10:00", event["start_time"])
        self.assertIsNone(event["end_time"])
        self.assertEqual("本校剣道場", event["venue"])
        self.assertIsNone(event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertIsNone(event["fee"])
        self.assertFalse(event["application_required"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertEqual(
            "https://www.instagram.com/p/DhIRqRZqYKo/",
            event["source_url"],
        )
        self.assertEqual("2026-12-27", event["review_due_at"])
        self.assertIn("老若男女問わず", event["raw_note"])
        self.assertIn("午前中", event["raw_note"])

    def test_jishinjuku_year_end_keiko_is_valid_and_listed(self) -> None:
        organization = find_organization(load_organizations(), "jishinjuku")
        self.assertEqual("慈心塾（じしんじゅく）", organization.name)
        self.assertEqual("千葉県", organization.area)
        self.assertEqual(
            "https://www.facebook.com/share/1AQvUtgT93/",
            organization.website_url,
        )
        self.assertEqual("sns", organization.source_type)
        self.assertEqual("manual", organization.scraper_type)
        self.assertFalse(organization.scraper_enabled)
        self.assertEqual("open_keiko", organization.event_type)
        self.assertEqual("anyone", organization.default_participation_type)
        self.assertFalse(organization.default_application_required)

        events = [
            event
            for event in load_manual_events()
            if event["organization_id"] == "jishinjuku"
        ]
        self.assertEqual(1, len(events))
        event = events[0]
        self.assertEqual(
            "jishinjuku-20261230-0900-43ce9f53",
            event["event_id"],
        )
        self.assertEqual(
            "慈心塾presents 2026爆絶稽古納め〜踊り狂っちゃえ〜",
            event["title"],
        )
        self.assertEqual("open_keiko", event["event_type"])
        self.assertEqual("2026-12-30", event["event_date"])
        self.assertEqual("水", event["weekday"])
        self.assertEqual("09:00", event["start_time"])
        self.assertEqual("15:00", event["end_time"])
        self.assertEqual("成田市立公津の杜小学校体育館", event["venue"])
        self.assertEqual("千葉県", event["area"])
        self.assertIsNone(event["address"])
        self.assertIsNone(event["access"])
        self.assertEqual("500円", event["fee"])
        self.assertEqual("anyone", event["participation_type"])
        self.assertFalse(event["application_required"])
        self.assertEqual(
            "https://www.facebook.com/share/1AQvUtgT93/",
            event["source_url"],
        )
        self.assertEqual("sns", event["source_type"])
        self.assertEqual("manual", event["update_mode"])
        self.assertEqual("active", event["status"])
        self.assertEqual("2026-12-24T09:51:00+09:00", event["verified_at"])
        self.assertEqual("2026-12-29", event["review_due_at"])
        self.assertIn("主催者DM", event["raw_note"])
        self.assertIn("当日受付", event["raw_note"])
        self.assertIn("住所・アクセスは公式情報で確認できない", event["raw_note"])

        index_html = (
            Path(__file__).resolve().parents[1] / "public" / "index.html"
        ).read_text(encoding="utf-8")
        self.assertIn("<h3>慈心塾（じしんじゅく）</h3>", index_html)

    def test_waguri_kendo_january_open_keiko_events_are_valid(self) -> None:
        organization = find_organization(load_organizations(), "waguri_kendo")
        self.assertEqual("一風会", organization.name)
        self.assertEqual("埼玉県", organization.area)
        self.assertEqual("https://www.instagram.com/waguri_kendo/", organization.website_url)

        events = {
            event["event_id"]: event
            for event in load_manual_events()
            if event["organization_id"] == "waguri_kendo"
            and event["event_id"]
            in {
                "waguri_kendo-20270109-1930-6baf1463",
                "waguri_kendo-20270117-1500-39135a9d",
            }
        }
        self.assertEqual(2, len(events))
        expected = {
            "waguri_kendo-20270109-1930-6baf1463":
                ("2027-01-09", "土", "19:30", "21:30", "2027-01-08"),
            "waguri_kendo-20270117-1500-39135a9d":
                ("2027-01-17", "日", "15:00", "17:00", "2027-01-16"),
        }
        for event_id, (date, weekday, start, end, review_due) in expected.items():
            event = events[event_id]
            self.assertEqual("一風会 オープン稽古", event["title"])
            self.assertEqual("open_keiko", event["event_type"])
            self.assertEqual(date, event["event_date"])
            self.assertEqual(weekday, event["weekday"])
            self.assertEqual(start, event["start_time"])
            self.assertEqual(end, event["end_time"])
            self.assertEqual("越谷市立総合体育館 2階 武道場", event["venue"])
            self.assertEqual("埼玉県", event["area"])
            self.assertEqual(
                "〒343-0011 埼玉県越谷市増林二丁目33番地",
                event["address"],
            )
            self.assertEqual("駐車場あり", event["access"])
            self.assertEqual("1人300円", event["fee"])
            self.assertEqual("contact_required", event["participation_type"])
            self.assertFalse(event["application_required"])
            self.assertEqual(
                "https://www.instagram.com/p/DhaG_idTCM6/",
                event["source_url"],
            )
            self.assertEqual("2026-12-27T10:11:46+09:00", event["verified_at"])
            self.assertEqual(review_due, event["review_due_at"])
            self.assertEqual("active", event["status"])
            self.assertIn("駐車場あり", event["raw_note"])
            self.assertIn("事前連絡必須", event["raw_note"])
            self.assertIn("申込必須ではない", event["raw_note"])


if __name__ == "__main__":
    unittest.main()
