import unittest
from pathlib import Path
from unittest.mock import patch

from kendo_keiko.models import Organization
from kendo_keiko.scrapers.chibakenoukai import scrape


class ChibakenoukaiScraperTests(unittest.TestCase):
    def setUp(self) -> None:
        self.organization = Organization(
            organization_id="chibakenoukai",
            name="千葉剣桜会",
            area="千葉県",
            website_url="https://chibakenoukai.wixsite.com/my-site-3",
            source_type="official_site",
            scraper_type="chibakenoukai",
            scraper_enabled=True,
            event_type="open_keiko",
            notes="公式Wixサイトの稽古予定表から取得",
            default_participation_type="anyone",
            default_application_required=False,
        )

    @patch("kendo_keiko.scrapers.chibakenoukai.fetch")
    def test_scrapes_schedule_from_official_wix_html(self, mock_fetch) -> None:
        fixture = Path("tests/fixtures/chibakenoukai.html").read_text(
            encoding="utf-8"
        )
        mock_fetch.return_value = fixture

        events = scrape(self.organization)

        self.assertEqual(
            ["2026-12-12", "2026-12-26", "2027-01-09", "2027-01-23"],
            [event.date for event in events],
        )
        self.assertEqual(
            {event.title for event in events},
            {"ビギナーズ稽古会"},
        )
        self.assertEqual(
            {event.start_time for event in events},
            {"11:00"},
        )
        self.assertEqual(
            {event.end_time for event in events},
            {"12:30"},
        )
        self.assertEqual(
            {event.venue for event in events},
            {"十余二小学校 体育館"},
        )
        self.assertEqual(
            {event.weekday for event in events},
            {"土"},
        )
        self.assertTrue(all(event.participation_type == "anyone" for event in events))
        self.assertTrue(all("申込不要" in (event.note or "") for event in events))
        mock_fetch.assert_called_once_with(self.organization.website_url)


if __name__ == "__main__":
    unittest.main()
