import datetime
import hashlib
import json
from typing import List
from zoneinfo import ZoneInfo

import dateutil
import icalendar
import urllib3
from bs4 import BeautifulSoup
from icalendar import Event

from scraper.base import Scraper


class SmithsAlternativeScraper(Scraper):

    def id(self) -> str:
        return "smiths-alternative"

    def url(self) -> str:
        return "https://www.smithsalternative.com/api/getCalendarEventsMultiCategory"

    def scrape(self) -> List[Event]:
        events_json = urllib3.request(
            "POST",
            self.url(),
            json={
                "backRange": 0,
                "daysOut": 60,
                "normalizeLocations": True,
                "dateFrom": datetime.date.today().isoformat(),
            },
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 5.1) AppleWebKit/537.36 (KHTML, like Gecko) "
                              "Chrome/31.0.1650.16 Safari/537.36"
            }
        ).data
        events_json = json.loads(events_json)["data"]

        events = []

        for event in events_json:
            dtstart = (dateutil.parser.isoparse(event["event_date"])
                  .replace(tzinfo=ZoneInfo('Australia/Sydney')))
            dtend = (dateutil.parser.isoparse(event["eventto_date"])
                       .replace(tzinfo=ZoneInfo('Australia/Sydney')))

            out = icalendar.Event()
            out.add("uid", f"{self.id()}-{event["master_id"]}")
            out.add("summary", event["title"])
            out.add("dtstart", dtstart)
            out.add("dtend", dtend)
            out.add("location", "Smiths Alternative, 76 Alinga St, Canberra ACT 2601")
            out.add("status", "CONFIRMED")
            events.append(out)

        return events

