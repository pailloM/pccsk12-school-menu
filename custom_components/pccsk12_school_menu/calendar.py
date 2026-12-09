from datetime import date, datetime, time, timedelta
import logging

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)
from homeassistant.util import dt as dt_util

from .const import (
    CONF_SCHOOL,
    CONF_SITE_ID,
    API_URL,
    WEEKS_TO_FETCH,
)

_LOGGER = logging.getLogger(__name__)
SCAN_INTERVAL = timedelta(hours=6)

MEAL_TIMES = {
    1: time(8, 55),
    2: time(11, 45),
}
EVENT_DURATION = timedelta(minutes=30)

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities,
) -> None:
    school = entry.data[CONF_SCHOOL]

    async def async_fetch_events():
        """Fetch events from MenuLogic and normalize them.

        Replace this with the verified MenuLogic API request and parser.
        Return a list of dicts with: start, end, summary, and optional
        description. `start` and `end` should be datetime objects.
        """
        raise NotImplementedError(
            "Connect this function to MenuLogic's verified menu API."
        )

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"MenuLogic menu: {school}",
        update_method=async_fetch_events,
        update_interval=SCAN_INTERVAL,
    )

    # Don't fail Home Assistant setup just because the remote API is down.
    try:
        await coordinator.async_config_entry_first_refresh()
    except NotImplementedError:
        coordinator.data = []
        _LOGGER.warning(
            "MenuLogic API adapter is not configured for school %s", school
        )
    except Exception:
        coordinator.data = []
        _LOGGER.exception("Could not fetch menu for %s", school)

    async_add_entities([MenuLogicCalendar(coordinator, school)])


class MenuLogicCalendar(CoordinatorEntity, CalendarEntity):
    """MenuLogic school menu calendar."""

    _attr_has_entity_name = True
    _attr_name = "School Menu"

    def __init__(self, coordinator, school: str) -> None:
        super().__init__(coordinator)
        self._school = school
        self._attr_unique_id = f"menulogic_{school.casefold().replace(' ', '_')}"

    @property
    def event(self) -> CalendarEvent | None:
        """Return the next event, if available."""
        now = dt_util.now()
        upcoming = [
            item for item in (self.coordinator.data or [])
            if item["end"] > now
        ]
        if not upcoming:
            return None

        item = min(upcoming, key=lambda event: event["start"])
        return CalendarEvent(
            start=item["start"],
            end=item["end"],
            summary=item["summary"],
            description=item.get("description"),
        )

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        """Return menu events in the requested range."""
        return [
            CalendarEvent(
                start=item["start"],
                end=item["end"],
                summary=item["summary"],
                description=item.get("description"),
            )
            for item in (self.coordinator.data or [])
            if item["start"] < end_date and item["end"] > start_date
        ]

def monday_of(value: date) -> date:
    """Return the Monday for the week containing value."""
    return value - timedelta(days=value.weekday())

def parse_week(
    payload: list,
    week_start: date,
    meal_time_id: int,
    school: str,
) -> list[dict]:
    """Convert MenuLogic's weekly response into calendar events."""
    events = []
    timezone = dt_util.get_default_time_zone()

    for day_data in payload:
        if not day_data.get("HasMenuItems"):
            continue

        day_number = day_data.get("DayNumber")
        if not isinstance(day_number, int) or not 1 <= day_number <= 7:
            continue

        event_date = week_start + timedelta(days=day_number - 1)
        categories = []

        for category in day_data.get("DayMenuItems", []):
            category_name = category.get("CategoryName", "Other")
            names = []
            seen = set()

            for item in category.get("MenuItems", []):
                name = item.get("Name", "").strip()
                if name and name not in seen:
                    names.append(name)
                    seen.add(name)

            if names:
                categories.append(f"{category_name}: {', '.join(names)}")

        if not categories:
            continue

        start = datetime.combine(
            event_date,
            MEAL_TIMES[meal_time_id],
            tzinfo=timezone,
        )
        end = start + EVENT_DURATION

        events.append(
            {
                "start": start,
                "end": end,
                "summary": f"{school} menu",
                "description": "\n".join(categories),
            }
        )

    return events

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities,
) -> None:
    """Set up the MenuLogic calendar."""
    school = entry.data[CONF_SCHOOL]
    site_id = entry.data[CONF_SITE_ID]
    session = async_get_clientsession(hass)


    async def async_fetch_events() -> list[dict]:
        """Fetch the current and upcoming MenuLogic menu weeks."""
        today = dt_util.now().date()
        first_monday = monday_of(today)
        events = []

        for week_offset in range(WEEKS_TO_FETCH):
            week_start = first_monday + timedelta(weeks=week_offset)

            for meal_time_id in MEAL_TIMES:
                try:
                    async with session.get(
                        API_URL,
                        params={
                        "siteID": site_id,
                        "mealTimeId": meal_time_id,
                        "startDate": week_start.isoformat(),
                        },
                        timeout=20,
                    ) as response:
                        response.raise_for_status()
                        payload = await response.json(content_type=None)

                    if not isinstance(payload, list):
                        _LOGGER.warning(
                            "Unexpected MenuLogic response for %s, week %s, meal %s",
                            school,
                            week_start,
                            meal_time_id,
                        )
                        continue

                    events.extend(parse_week(payload, week_start, meal_time_id, school))

                except Exception:
                    _LOGGER.exception(
                        "Could not fetch MenuLogic menu for %s, week %s, meal %s",
                        school,
                        week_start,
                        meal_time_id,
                    )

        return events

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=f"MenuLogic menu: {school}",
        update_method=async_fetch_events,
        update_interval=timedelta(hours=6),
    )

    await coordinator.async_config_entry_first_refresh()
    async_add_entities([MenuLogicCalendar(coordinator, school)])


class MenuLogicCalendar(CoordinatorEntity, CalendarEntity):
    """Calendar entity for a MenuLogic school menu."""

    _attr_has_entity_name = True
    _attr_name = "School Menu"

    def __init__(self, coordinator, school: str) -> None:
        super().__init__(coordinator)
        slug = "_".join(school.casefold().split())
        self._attr_unique_id = f"menulogic_{slug}"

    @property
    def event(self) -> CalendarEvent | None:
        """Return the next menu event."""
        now = dt_util.now()
        upcoming = [
            item
            for item in (self.coordinator.data or [])
            if item["end"] > now
        ]

        if not upcoming:
            return None

        item = min(upcoming, key=lambda event: event["start"])
        return CalendarEvent(
            start=item["start"],
            end=item["end"],
            summary=item["summary"],
            description=item["description"],
        )

    async def async_get_events(
        self,
        hass: HomeAssistant,
        start_date: datetime,
        end_date: datetime,
    ) -> list[CalendarEvent]:
        """Return menu events overlapping the requested range."""
        return [
            CalendarEvent(
                start=item["start"],
                end=item["end"],
                summary=item["summary"],
                description=item["description"],
            )
            for item in (self.coordinator.data or [])
            if item["start"] < end_date and item["end"] > start_date
        ]


