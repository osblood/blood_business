import re, time
from datetime import datetime, timezone

# One for both services.
NOW = int(time.time())
DAY = 86400
HOUR = 3600


def at(*parts):
    return int(datetime(*parts, tzinfo=timezone.utc).timestamp())


START = at(2026, 1, 5, 9)  # a Monday
AHEAD = 4 * 365 * DAY

RULES = [
    # Every frequency, plain and with an interval.
    *(f"FREQ={f};COUNT=9{more}" for f in "YEARLY MONTHLY WEEKLY DAILY HOURLY MINUTELY SECONDLY".split() for more in ("", ";INTERVAL=3", ";INTERVAL=50")),
    # By what a week, a month and a year have.
    "FREQ=WEEKLY;BYDAY=MO,WE,FR", "FREQ=WEEKLY;INTERVAL=2;BYDAY=SU,MO;WKST=SU", "FREQ=WEEKLY;INTERVAL=2;BYDAY=SU,MO;WKST=MO", "FREQ=WEEKLY;BYDAY=2MO", "FREQ=WEEKLY;BYDAY=TU;WKST=WE;INTERVAL=3",
    "FREQ=MONTHLY;BYMONTHDAY=31", "FREQ=MONTHLY;BYMONTHDAY=-1", "FREQ=MONTHLY;BYMONTHDAY=1,-1,15", "FREQ=MONTHLY;BYDAY=1MO", "FREQ=MONTHLY;BYDAY=-1FR", "FREQ=MONTHLY;BYDAY=MO,-1FR", "FREQ=MONTHLY;BYDAY=5TH", "FREQ=MONTHLY;BYDAY=FR;BYMONTHDAY=13",
    "FREQ=MONTHLY;BYDAY=MO,TU,WE,TH,FR;BYSETPOS=-1", "FREQ=MONTHLY;BYDAY=MO,TU,WE,TH,FR;BYSETPOS=1,-1,5", "FREQ=MONTHLY;BYSETPOS=2;BYDAY=TU;BYHOUR=8,20", "FREQ=MONTHLY;BYMONTHDAY=0", "FREQ=MONTHLY;INTERVAL=5;BYMONTHDAY=30,31",
    "FREQ=MONTHLY;BYDAY=MO;BYSETPOS=5", "FREQ=MONTHLY;BYMONTHDAY=10;BYHOUR=8,9;BYMINUTE=0,30;BYSETPOS=3",
    "FREQ=YEARLY;BYMONTH=2;BYMONTHDAY=29", "FREQ=YEARLY;BYDAY=20MO", "FREQ=YEARLY;BYDAY=-1SU;BYMONTH=3,10", "FREQ=YEARLY;BYDAY=1MO,-1MO", "FREQ=YEARLY;BYMONTH=6", "FREQ=YEARLY;BYMONTH=6,1;BYDAY=MO", "FREQ=YEARLY;BYDAY=53FR", "FREQ=YEARLY;BYYEARDAY=1,100,-1", "FREQ=YEARLY;BYYEARDAY=366", "FREQ=YEARLY;BYYEARDAY=-366",
    "FREQ=YEARLY;BYWEEKNO=1", "FREQ=YEARLY;BYWEEKNO=1;BYDAY=MO", "FREQ=YEARLY;BYWEEKNO=53", "FREQ=YEARLY;BYWEEKNO=-1", "FREQ=YEARLY;BYWEEKNO=52;BYDAY=SU,SA", "FREQ=YEARLY;BYWEEKNO=20;WKST=SU", "FREQ=YEARLY;BYWEEKNO=1,53,-1;WKST=TH", "FREQ=YEARLY;BYWEEKNO=-53", "FREQ=YEARLY;BYWEEKNO=52,-2;WKST=SA", "FREQ=YEARLY;BYWEEKNO=5;BYMONTH=2",
    "FREQ=DAILY;BYDAY=MO,TU", "FREQ=DAILY;BYDAY=1MO", "FREQ=DAILY;BYMONTH=2;INTERVAL=3", "FREQ=DAILY;BYMONTHDAY=1,-1", "FREQ=DAILY;BYHOUR=6,18;BYMINUTE=0,15", "FREQ=DAILY;BYSECOND=0,30;BYSETPOS=2", "FREQ=DAILY;BYHOUR=1;BYMONTH=3,10",
    # Within the day.
    "FREQ=HOURLY;BYHOUR=9,17", "FREQ=HOURLY;BYHOUR=8", "FREQ=HOURLY;INTERVAL=2;BYHOUR=8", "FREQ=HOURLY;INTERVAL=7;BYDAY=TU", "FREQ=HOURLY;BYMINUTE=0,20,40;COUNT=20", "FREQ=HOURLY;BYMONTH=2", "FREQ=HOURLY;BYDAY=1TU;COUNT=9", "FREQ=HOURLY;BYYEARDAY=40", "FREQ=HOURLY;INTERVAL=24;BYHOUR=10",
    "FREQ=MINUTELY;BYMINUTE=15", "FREQ=MINUTELY;INTERVAL=90;BYDAY=WE", "FREQ=MINUTELY;BYHOUR=12;BYMINUTE=0;BYDAY=SA", "FREQ=MINUTELY;INTERVAL=7;BYHOUR=10,11;COUNT=30", "FREQ=MINUTELY;INTERVAL=60;BYMINUTE=1", "FREQ=MINUTELY;BYSECOND=5,10;BYSETPOS=-1;COUNT=5", "FREQ=MINUTELY;INTERVAL=1441;COUNT=5", "FREQ=MINUTELY;BYMONTHDAY=20;COUNT=3",
    "FREQ=SECONDLY;INTERVAL=3600", "FREQ=SECONDLY;BYSECOND=30;COUNT=5", "FREQ=SECONDLY;INTERVAL=45;BYMINUTE=30;COUNT=9", "FREQ=SECONDLY;INTERVAL=60;BYSECOND=1", "FREQ=SECONDLY;BYDAY=WE;COUNT=3", "FREQ=SECONDLY;BYHOUR=11;BYMINUTE=5;BYSECOND=7;COUNT=4", "FREQ=SECONDLY;INTERVAL=86401;COUNT=4", "FREQ=SECONDLY;BYHOUR=10;BYSETPOS=1;COUNT=3",
    # Where it ends.
    "FREQ=DAILY;COUNT=0", "FREQ=DAILY;INTERVAL=0", "FREQ=DAILY;COUNT=1", "FREQ=DAILY;UNTIL=20260110T090000Z", "FREQ=DAILY;UNTIL=20260110T085959Z", "FREQ=DAILY;UNTIL=20260105T090000Z", "FREQ=DAILY;UNTIL=20260105T085959Z", "FREQ=DAILY;UNTIL=20260110T235960Z", "FREQ=DAILY;UNTIL=20260110T090000", "FREQ=DAILY;UNTIL=20260110",
    "FREQ=DAILY;UNTIL=19990101T000000Z", "FREQ=DAILY;UNTIL=20260231T090000Z", "FREQ=DAILY;UNTIL=soon", "FREQ=DAILY;UNTIL=", "FREQ=DAILY;UNTIL=20260110T09000Z", "FREQ=DAILY;UNTIL=20260110T250000Z", "FREQ=DAILY;UNTIL=20260110Z", "FREQ=DAILY;COUNT=3;UNTIL=20260106T100000Z",
    # How it is written.
    "RRULE:FREQ=DAILY;COUNT=2", "RRULE:RRULE:FREQ=DAILY;COUNT=2", " RRULE:FREQ=DAILY;COUNT=2 ", "freq=daily;count=2", "FREQ=DAILY;;COUNT=2;", "FREQ=DAILY;COUNT=+2", "FREQ=DAILY;COUNT=02", "EXRULE:FREQ=DAILY;COUNT=2", "RDATE:FREQ=DAILY", "FOO:FREQ=DAILY", "FOO;FREQ=DAILY", "RRULE;X=1:FREQ=DAILY;COUNT=2", "RRULE;:FREQ=DAILY;COUNT=2", "RRULE;FREQ=DAILY", "rrule:FREQ=DAILY",
    "FREQ=DAILY;COUNT=2\nBYDAY=MO", "\nFREQ=DAILY", "x:FREQ=DAILY;COUNT=2", "FREQ", "FREQ=", "=DAILY", "FREQ=FORTNIGHTLY", "FREQ=daily;FREQ=DAILY", "FREQ=DAILY;freq=WEEKLY", "COUNT=3", "nonsense", ";", ":", "FREQ=DAILY;X=1", "FREQ=DAILY;byeaster=1", "FREQ=DAILY;COUNT", "FREQ=DAILY;COUNT=1=2", "FREQ=DAILY;BYDAY=MO;BYWEEKDAY=TU",
    # Values that it cannot have.
    *(f"FREQ=DAILY;{x}" for x in ("COUNT=-1", "COUNT=", "COUNT=x", "COUNT=4294967296", "COUNT= 1", "INTERVAL=65536", "INTERVAL=-1", "INTERVAL=1.5", "INTERVAL=", "WKST=", "WKST=XX", "WKST=1MO", "WKST=mo;COUNT=2",
                                  "BYSETPOS=x", "BYSETPOS=0", "BYSETPOS=367", "BYSETPOS=-400", "BYSETPOS=", "BYSETPOS=2147483648", "BYMONTH=0", "BYMONTH=13", "BYMONTH=1,x", "BYMONTH=", "BYMONTH=-1", "BYMONTH=+3,03;COUNT=2", "BYMONTH=1,,2",
                                  "BYMONTHDAY=32", "BYMONTHDAY=-32", "BYMONTHDAY=1,", "BYYEARDAY=367", "BYYEARDAY=0", "BYYEARDAY=5", "BYWEEKNO=54", "BYWEEKNO=0", "BYWEEKNO=5", "BYDAY=", "BYDAY=XX", "BYDAY=MONDAY", "BYDAY=0MO;COUNT=2", "BYDAY=xMO;COUNT=2",
                                  "BYDAY=+1MO;COUNT=2", "BYDAY=54MO", "BYDAY=-53MO", "BYDAY=99999MO;COUNT=2", "BYDAY=mo;COUNT=2", "BYDAY= MO;COUNT=2", "BYDAY=MO,", "BYDAY=M", "BYDAY=\u00e9MO;COUNT=2", "BYDAY=M\u00e9", "BYHOUR=24", "BYHOUR=-1", "BYHOUR=x", "BYMINUTE=60", "BYMINUTE=x", "BYSECOND=60", "BYSECOND=-1", "BYHOUR=", "BYHOUR=3,3,2;COUNT=3")),
    "FREQ=WEEKLY;BYMONTHDAY=5", "FREQ=WEEKLY;BYMONTHDAY=-5", "FREQ=WEEKLY;BYYEARDAY=5", "FREQ=MONTHLY;BYYEARDAY=5", "FREQ=YEARLY;BYWEEKNO=0", "FREQ=YEARLY;BYYEARDAY=0,5", "FREQ=MONTHLY;BYWEEKNO=5", "FREQ=HOURLY;BYWEEKNO=5", "FREQ=SECONDLY;BYSETPOS=1", "FREQ=MONTHLY;BYDAY=6MO", "FREQ=MONTHLY;BYDAY=-5MO", "FREQ=WEEKLY;BYDAY=9MO", "FREQ=HOURLY;BYDAY=5MO",
    "FREQ=MINUTELY;BYDAY=10MO", "FREQ=SECONDLY;BYDAY=-9MO", "FREQ=WEEKLY;BYSETPOS=54;BYDAY=MO", "FREQ=MONTHLY;BYSETPOS=32;BYDAY=MO", "FREQ=HOURLY;BYSETPOS=25;BYDAY=MO", "FREQ=MINUTELY;BYSETPOS=61;BYDAY=MO", "FREQ=SECONDLY;BYSETPOS=-61;BYDAY=MO", "FREQ=YEARLY;BYSETPOS=-367",
    # A day that never comes.
    "FREQ=YEARLY;BYMONTH=2;BYMONTHDAY=30", "FREQ=DAILY;BYMONTH=2;BYMONTHDAY=30", "FREQ=MONTHLY;BYMONTH=2;BYMONTHDAY=30",
]

ZONES = ["Europe/Brussels", "America/New_York", "Australia/Lord_Howe", "Africa/Casablanca", "Asia/Kolkata", "America/Sao_Paulo", "Pacific/Apia", "Europe/Dublin", "Asia/Tehran", "America/Santiago", "Etc/GMT+5", "UTC", "GMT", "EST5EDT", "Asia/Beirut", "Antarctica/Troll"]


def steps(c):
    now = NOW
    soon = (now // DAY + 10) * DAY + 9 * HOUR
    c("calendar_ping")
    cal = c("calendar_set", data={"name": "Team, \\work; all", "timezone": "Europe/Brussels"})
    plain = c("calendar_set", data={"name": "No zone"})
    odd = c("calendar_set", data={"name": "Odd zone", "timezone": "Mars/Base"})
    empty = c("calendar_set", data={"name": "Empty zone", "timezone": ""})
    c("calendar_get_ics", calendar_sid="zzzz")
    c("calendar_get_ics", calendar_sid=plain)

    def event(title, start=START, length=HOUR, where=plain, **more):
        return c("event_set", data={"title": title, "calendar_sid": where, "start_time": start, "end_time": start + length, "status": "published", "priority": "normal", "transparency": "busy", "public": False, **more})

    def seen(start, end, where=None):
        return c("event_get_in_range", req={"start_time": start, "end_time": end, **({"calendar_sid": where} if where else {})})

    def who(sid=None, email=None, status="pending", **more):
        return {**({"person_sid": sid} if sid is not None else {}), **({"email": email} if email is not None else {}), "status": status, "required": True, "admin": False, "log": [], **more}

    # What an event may not be.
    event("backwards", length=-1)
    event("no length", length=0)
    event("not a whole day", is_all_day=True)
    event("ends in a day", start=at(2026, 1, 5), length=HOUR, is_all_day=True)
    event("whole day", start=at(2026, 1, 5), length=DAY, is_all_day=True)
    event("half a change", recurrence_id=START)
    event("the other half", recurrence_parent_sid="zzzz")
    event("nobody", attendees=[who()])
    event("nobody", attendees=[who(email="")])
    event("of no calendar", where="zzzz")
    event("rule of blanks", rrule=" ")
    event("unknown zone", timezone="Nowhere/Land", rrule="FREQ=DAILY")
    event("unknown zone, but once", timezone="Nowhere/Land")
    event("empty zone", timezone="", rrule="FREQ=DAILY;COUNT=2")
    event("small letters", timezone="europe/brussels", rrule="FREQ=DAILY;COUNT=2")
    event("whole days in an unknown zone", start=at(2026, 1, 5), length=DAY, is_all_day=True, timezone="Nowhere/Land", rrule="FREQ=DAILY;COUNT=2")
    event("all at once", length=-1, rrule="nonsense", attendees=[who()])
    c("event_list_full")
    seen(START - DAY, START + 5 * DAY)
    lone = event("odd", where=odd)
    seen(START - DAY, START + DAY, odd)
    c("event_set", data={**(c("event_get", sid=lone) or {}), "rrule": "FREQ=DAILY"})
    seen(START - DAY, START + DAY, odd)
    seen(START - DAY, START + DAY)
    c("event_delete", sid=lone)

    # The window.
    seen(START, START)
    seen(START, START - 1)
    seen(START, START + 3660 * DAY)
    seen(START, START + 3660 * DAY + 1)
    seen(START, START + DAY, "zzzz")
    seen(START + HOUR, START + 2 * HOUR)
    seen(START + HOUR - 1, START + 2 * HOUR)
    seen(START - HOUR, START)
    seen(START - HOUR, START + 1)
    seen(0, 1)

    # Each rule at three starts, in the zone of a calendar that has none and in one with summer time.
    for rule in RULES:
        for start, zone in ((START, None), (at(2027, 10, 30, 0, 30), "Europe/Brussels"), (at(2024, 2, 29, 23, 59, 58), "America/New_York")):
            sid = event("r", start=start, length=600, where=empty, rrule=rule, **({"timezone": zone} if zone else {}))
            if sid:
                seen(start, start + AHEAD, empty)
                seen(start + 300 * DAY, start + 330 * DAY, empty)
                c("event_delete", sid=sid)

    # Clocks that are set forward and back.
    for zone in ZONES:
        for year in (1995, 2026, 2098, 2104):
            for hour in (0, 1, 2, 3, 23):
                sid = event("z", start=at(year, 1, 5, hour, 30), length=600, where=empty, timezone=zone, rrule="FREQ=DAILY")
                if sid:
                    seen(at(year, 1, 5), at(year + 1, 1, 5), empty)
                    c("event_delete", sid=sid)
        sid = event("z", start=at(2026, 1, 1), length=600, where=empty, timezone=zone, rrule="FREQ=HOURLY;INTERVAL=5")
        seen(at(2026, 1, 1), at(2027, 1, 1), empty)
        c("event_delete", sid=sid)

    # A series with a time left out, one moved, and one called off.
    series = event("Standup", where=cal, rrule="FREQ=DAILY;COUNT=6", length=900, uid="standup@test", timezone="Europe/Brussels")
    c("event_skip_occurrence", req={"event_sid": series, "recurrence_id": START + 2 * DAY})
    c("event_skip_occurrence", req={"event_sid": series, "recurrence_id": START + DAY})
    c("event_skip_occurrence", req={"event_sid": series, "recurrence_id": START + DAY})
    c("event_skip_occurrence", req={"event_sid": series, "recurrence_id": 12345})
    c("event_skip_occurrence", req={"event_sid": "zzzz", "recurrence_id": START})
    moved = event("Standup, later", start=START + 3 * DAY + 5 * HOUR, where=cal, recurrence_parent_sid=series, recurrence_id=START + 3 * DAY)
    event("Standup, off", start=START + 4 * DAY, where=cal, recurrence_parent_sid=series, recurrence_id=START + 4 * DAY, status="cancelled")
    event("A rule of its own", where=cal, recurrence_parent_sid=series, recurrence_id=START, rrule="FREQ=DAILY")
    c("event_skip_occurrence", req={"event_sid": moved, "recurrence_id": START})
    seen(START, START + 10 * DAY, cal)
    seen(START + 3 * DAY, START + 3 * DAY + HOUR, cal)

    # Who is invited.
    ann = c("person_save", data={"name": "Ann", "email": "ann@example.org"})
    bob = c("person_save", data={"name": "Bob"})
    party = event("Party", start=soon, organizer_sid=bob)
    for more in ({"person_sid": ann, "name": "Ann", "note": "Please come"}, {"person_sid": ann}, {"email": "Guest@Example.org", "required": False}, {"email": "guest@example.ORG"}, {"person_sid": "", "email": ""}, {}, {"person_sid": "", "email": "x@example.org", "name": "", "invited_by_sid": bob, "note": ""},
                 {"person_sid": "zzzz"}, {"email": " "}, {"person_sid": bob, "email": "bob@example.org", "invited_by_sid": ""}):
        c("event_add_attendee", req={"event_sid": party, "required": True, **more})
    c("event_add_attendee", req={"event_sid": "zzzz", "required": True, "person_sid": ann})
    c("event_add_attendee", req={"event_sid": "zzzz", "required": True})
    for x in (ann, "GUEST@example.org", "nobody", ""):
        c("event_get_pending_invites", attendee=x)
    for x, status, more in ((ann, "accepted", {"remark": "Yes"}), ("Guest@example.org", "declined", {"remark": ""}), (ann, "tentative", {}), (ann, "pending", {}), ("nobody", "accepted", {}), (bob, "declined", {"remark": " "})):
        c("event_update_attendee_status", req={"event_sid": party, "attendee": x, "status": status, **more})
    c("event_update_attendee_status", req={"event_sid": "zzzz", "attendee": ann, "status": "pending"})
    c("event_update_attendee_status", req={"event_sid": "zzzz", "attendee": ann, "status": "accepted"})
    for x in (ann, bob, "x@example.org"):
        c("event_get_pending_invites", attendee=x)
    for x in ("X@example.org", "nobody", "x@example.org"):
        c("event_remove_attendee", req={"event_sid": party, "attendee": x})
    c("event_remove_attendee", req={"event_sid": "zzzz", "attendee": ann})
    event("Over", start=now - 2 * DAY, attendees=[who(ann)])
    event("Series that began long ago", start=now - 400 * DAY, rrule="FREQ=WEEKLY", attendees=[who(ann), who(ann)])
    event("Not sent yet", start=soon - DAY, status="draft", attendees=[who(ann)])
    event("Earlier", start=soon - DAY, attendees=[who(None, "ANN@example.org"), who(ann)])
    for x in (ann, "ann@example.org"):
        c("event_get_pending_invites", attendee=x)

    # Who is busy, and which room.
    room = c("resource_set", data={"name": "Room", "kind": "room", "bookable": True})
    shut = c("resource_set", data={"name": "Store", "kind": "room", "bookable": False})
    talk = event("Talk", start=soon, resource_sids=[room], organizer_sid=ann, attendees=[who(bob, status="accepted")])
    event("Free", start=soon, transparency="free", resource_sids=[room], organizer_sid=ann)
    event("Off", start=soon, status="cancelled", resource_sids=[room], organizer_sid=ann)
    event("Draft", start=soon + HOUR, status="draft", resource_sids=[room], organizer_sid=ann, length=60)
    event("Refused", start=soon, attendees=[who(bob, status="declined")])
    event("Daily", start=soon - 3 * DAY, rrule="FREQ=DAILY", resource_sids=[room, shut], attendees=[who(ann, status="tentative")])
    for more in ({}, {"person_sids": [ann]}, {"person_sids": [ann, bob], "resource_sids": [room, shut]}, {"resource_sids": [room], "ignore_event_sid": talk}, {"resource_sids": [room, "zzzz"]}, {"resource_sids": [shut, shut]}, {"person_sids": ["zzzz", ""]}, {"person_sids": [ann, ann]}):
        c("event_get_busy", req={"start_time": soon - DAY, "end_time": soon + 2 * DAY, "person_sids": [], "resource_sids": [], **more})
    c("event_get_busy", req={"start_time": soon, "end_time": soon, "person_sids": [], "resource_sids": ["zzzz"]})

    # What to be reminded of.
    def bell(minutes, how="notification"):
        return {"before_minutes": minutes, "method": how}

    event("Rings", start=soon + 5 * DAY, reminders=[bell(10), bell(1440, "email"), bell(0)], attendees=[who(ann), who(None, "no@example.org", "declined"), who(None, "yes@example.org", "accepted")])
    event("Rings daily", start=soon + 4 * DAY, rrule="FREQ=DAILY;COUNT=3", reminders=[bell(30)])
    event("Rings not", start=soon + 5 * DAY, status="cancelled", reminders=[bell(10)])
    event("Nor this", start=soon + 5 * DAY, status="draft", reminders=[bell(10)])
    event("This does", start=soon + 5 * DAY, status="completed", reminders=[bell(10)])
    for a, b in ((soon + 4 * DAY, soon + 6 * DAY), (soon + 5 * DAY - 600, soon + 5 * DAY - 599), (soon + 5 * DAY - 599, soon + 5 * DAY), (soon + 5 * DAY, soon + 5 * DAY + 1), (soon, soon), (soon, soon + 4000 * DAY)):
        c("event_get_due_reminders", req={"start_time": a, "end_time": b})

    # Out as text, in again on another calendar, and once more on its own.
    def text(sid):
        out = c("calendar_get_ics", calendar_sid=sid)
        method, params, answer = c.log[-1]
        if isinstance(answer, str):
            c.log[-1] = (method, params, re.sub(r"DTSTAMP:\w+", "DTSTAMP:", answer))
        return out or ""

    event("Long " + "h\u00e9 \u20ac\U0001f600 " * 30, where=cal, description="a\\b;c,d\ne\r\nf\rg: \"h\" \\n", tags=["x,y", "z;", " blank ", ""], color="red",
          locations=[{"name": "Room 1, left", "cat": "physical"}, {"name": "Online", "cat": "online", "url": "https://example.org/a;b,c?" + "q" * 80}], reminders=[bell(15), bell(60, "email")],
          attendees=[who(None, "a@example.org", "accepted", name="A \"the\" B; C, D: E"), who(None, "b@example.org", "declined", required=False), who(None, "c@example.org", "tentative"), who(ann, name="No email"), who(ann, "", "pending"), who(None, "d@example.org", name="")])
    event("Whole days", where=cal, start=at(2026, 3, 28), length=2 * DAY, is_all_day=True, rrule=" RRULE:FREQ=WEEKLY;COUNT=3", exdates=[at(2026, 4, 4)], transparency="free", status="cancelled")
    event("Draft", where=cal, status="draft")
    event("", where=cal, status="completed", start=at(1970, 1, 1, 1), uid="own;uid,1", organizer_sid=ann, priority="urgent", description="")
    event("Far", where=cal, start=at(2105, 12, 31, 23), length=2 * HOUR)
    out = text(cal)
    for where in (plain, cal, cal):
        c("calendar_import_ics", req={"calendar_sid": where, "ics": out})
        c("event_list_full")
        text(where)
    c("calendar_import_ics", req={"calendar_sid": "zzzz", "ics": out})

    # Texts of others.
    other = c("calendar_set", data={"name": "Others", "timezone": "Europe/Brussels"})

    def given(*lines, end="\r\n", around=True, where=other):
        body = end.join(["BEGIN:VCALENDAR", "VERSION:2.0", *lines, "END:VCALENDAR", ""] if around else lines)
        c("calendar_import_ics", req={"calendar_sid": where, "ics": body})

    def one(*lines, **more):
        given("BEGIN:VEVENT", *lines, "END:VEVENT", **more)

    n = 0
    for lines in [
        ["DTSTART:20260701T090000Z"], ["DTSTART:20260701T090000"], ["DTSTART;TZID=America/New_York:20260701T090000", "DTEND;TZID=America/New_York:20260701T100000"], ['DTSTART;TZID="Asia/Tokyo":20260701T090000'], ["DTSTART;TZID=Mars/Base:20260701T090000"], ["DTSTART;TZID=:20260701T090000"],
        ["DTSTART;VALUE=DATE:20260701"], ["DTSTART:20260701"], ["DTSTART;value=date:20260701", "DTEND;VALUE=DATE:20260703"], ["DTSTART;VALUE=DATE:20260701T090000"], ["DTSTART:20260329T023000"], ["DTSTART:20261025T023000"], ["DTSTART;TZID=America/New_York:20260308T023000"],
        *([f"DTSTART:{x}"] for x in ("", "soon", "2026", "20260231", "20261301", "20260100", "20260701T", "20260701T0900", "20260701T090000ZZ", "20260701T250000", "20260701T096000", "20260701T090060Z", "20260701T090061", "20260701 090000", "20260701t090000", "20260701T09:00:00", "+20260701T090000", "-0010101T000000", " 20260701T090000Z ", "20260701T090000z", "Z", "2026070", "202607011", "19700101T000000Z", "20260701T 9 0 0")),
        ["DTSTART:20260701T090000Z", "DTEND:20260701T080000Z"], ["DTSTART:20260701T090000Z", "DTEND:x"], [], ["dtstart:20260701T090000Z"], ["DTSTART:20260701T090000Z", "DTSTART:20270701T090000Z"],
        ["DTSTART:20260701T090000Z", "RRULE:FREQ=WEEKLY;BYDAY=WE", "EXDATE:20260708T090000Z,20260715T090000Z", "EXDATE;TZID=Asia/Tokyo:20260722T180000"], ["DTSTART:20260701T090000Z", "RRULE:nonsense"], ["DTSTART:20260701T090000Z", "RRULE:"], ["DTSTART:20260701T090000Z", "EXDATE:"], ["DTSTART:20260701T090000Z", "EXDATE:20260708T090000Z,"],
        ["DTSTART:20260701T090000Z", "SUMMARY:A\\, b\\; c\\n d\\\\n e\\: f\\x\\", "DESCRIPTION:one", " two", "\tthree\\N four\\\\\\, five"], ["DTSTART:20260701T090000Z", "SUMMARY:", "DESCRIPTION:"], ["DTSTART:20260701T090000Z", "SUMMARY;LANGUAGE=en;X=\"a:b;c\":Quoted"], ["DTSTART:20260701T090000Z", "SUMMARY;X:No value"], ["DTSTART:20260701T090000Z", "SUMMARY;X=\"a\",\"b\":List"],
        ["DTSTART:20260701T090000Z", "SUMMARY;X=\"\":Empty"], ["DTSTART:20260701T090000Z", "SUMMARY;VALUE=URI:a\\,b"], ["DTSTART:20260701T090000Z", "SUMMARY;VALUE=TEXT:a\\,b"], ["DTSTART:20260701T090000Z", "SUMMARY;VALUE=ODD:a\\\\,b"], ["DTSTART:20260701T090000Z", "summary:small"], ["DTSTART:20260701T090000Z", "SUMMARY:first", "SUMMARY:second"],
        ["DTSTART:20260701T090000Z", "CATEGORIES:a,b\\,c, d ,,e", "STATUS:TENTATIVE", "TRANSP:TRANSPARENT"], ["DTSTART:20260701T090000Z", "STATUS:cancelled", "TRANSP:OPAQUE"], ["DTSTART:20260701T090000Z", "STATUS:CANCELLED", "CATEGORIES:x", "CATEGORIES:y"], ["DTSTART:20260701T090000Z", "RESOURCES:a", "CLASS:PRIVATE", "PRIORITY:1"],
        ["DTSTART:20260701T090000Z", "LOCATION:Here\\, there"], ["DTSTART:20260701T090000Z", "URL:https://example.org/a\\,b"], ["DTSTART:20260701T090000Z", "LOCATION:Here", "URL:https://example.org"], ["DTSTART:20260701T090000Z", "LOCATION:", "URL:"],
        ["DTSTART:20260701T090000Z", "ATTENDEE:mailto:a@example.org", "ATTENDEE;CN=B;PARTSTAT=ACCEPTED;ROLE=OPT-PARTICIPANT:MAILTO:b@example.org", 'ATTENDEE;CN="C, D";PARTSTAT="DECLINED";ROLE="OPT-PARTICIPANT":c@example.org', "ATTENDEE;cn=E;partstat=TENTATIVE:Mailto:e@example.org", "ATTENDEE:mailto:", "ATTENDEE:", "ATTENDEE;PARTSTAT=accepted;CN:mailto:f@example.org"],
        ["DTSTART:20260701T090000Z", "BEGIN:VALARM", "ACTION:DISPLAY", "SUMMARY:of the alarm", "TRIGGER:-PT15M", "END:VALARM", "SUMMARY:of the event"], ["DTSTART:20260701T090000Z", "BEGIN:VALARM", "END:VEVENT"], ["DTSTART:20260701T090000Z", "BEGIN:VALARM"], ["DTSTART:20260701T090000Z", "END:VALARM"], ["DTSTART:20260701T090000Z", "BEGIN:VALARM", "END:VALARMS"],
        ["DTSTART:20260701T090000Z", "no colon here"], ["DTSTART:20260701T090000Z", "nocolon"], ["DTSTART:20260701T090000Z", ""], ["DTSTART:20260701T090000Z", "", "  ", "SUMMARY:After blanks"], ["DTSTART:20260701T090000Z", ":value"], ["DTSTART:20260701T090000Z", "@x:1"], ["DTSTART:20260701T090000Z", "END"], ["DTSTART:20260701T090000Z", "BEGIN"], ["DTSTART:20260701T090000Z", "ENDING:x", "BEGINNER:y"],
        ["DTSTART:20260701T090000Z", "\u00e9t\u00e9:x", "SUMMARY: spaces  "], ["DTSTART:20260701T090000Z", "RECURRENCE-ID:20260708T090000Z"], ["DTSTART:20260701T090000Z", "SUMMARY:a\rb"], ["DTSTART:20260701T090000Z", "X-FOO;A=1;B:SUMMARY:x"], ["DTSTART:20260701T090000Z", "SUMMARY ;A=b:x"], ["DTSTART:20260701T090000Z", "SUMMARY;A=b;:x"], ["DTSTART:20260701T090000Z", "begin:valarm", "end:valarm", "SUMMARY:small begin"],
    ]:
        for end in ("\r\n", "\n"):
            n += 1
            one(f"UID:u{n}@test", *lines, end=end)
    one("DTSTART:20260701T090000Z")
    one("UID:", "DTSTART:20260701T090000Z")
    one("UID:a\\,b", "DTSTART:20260701T090000Z")
    given()
    given("BEGIN:VTODO", "UID:t", "END:VTODO", "BEGIN:VEVENT", "UID:after", "DTSTART:20260701T090000Z", "END:VEVENT")
    given("BEGIN:vevent", "UID:small", "END:vevent")
    given("BEGIN:VTIMEZONE", "TZID:X", "BEGIN:STANDARD", "DTSTART:19701025T030000", "END:STANDARD", "END:VTIMEZONE")
    whole = ["BEGIN:VEVENT", "UID:alone", "DTSTART:20260701T090000Z", "END:VEVENT"]
    for lines in (whole, whole + whole, whole[:3], ["", *whole, ""], [*whole, "x"], [" ", *whole], ["x"], [""], ["", ""], ["BEGIN:VCALENDAR"], ["BEGIN:VCALENDAR", "END:VEVENT"], ["BEGIN:", "END:"], ["END:VCALENDAR"], ["BEGIN"], ["BEGIN:VCALENDAR", "\u00e9 x", "\u20ac", "END:VCALENDAR"], ["BEGIN:VCALENDAR", "A:b", "BEGIN:VEVENT", "UID:deep", "BEGIN:VALARM", "BEGIN:X", "END:Y"],
                  ["BEGIN:VCALENDAR X", "END:VCALENDAR"], ["BEGIN:VCALENDAR", "END:VCALENDAR", "BEGIN:VCALENDAR", "END:VCALENDAR"], ["\ufeffBEGIN:VCALENDAR", "END:VCALENDAR"]):
        for end in ("\r\n", "\n", "\r"):
            given(*lines, end=end, around=False)
    given("BEGIN:VEVENT\nUID:mixed\nDTSTART:20260701T090000Z\nSUMMARY:mixed\nEND:VEVENT", end="\r\n")
    change = ["BEGIN:VEVENT", "UID:s1", "RECURRENCE-ID:20260708T090000Z", "DTSTART:20260708T110000Z", "RRULE:FREQ=DAILY", "SUMMARY:Moved", "END:VEVENT"]
    base = ["BEGIN:VEVENT", "UID:s1", "DTSTART:20260701T090000Z", "RRULE:FREQ=WEEKLY", "SUMMARY:Weekly", "END:VEVENT"]
    given(*change)
    given(*change, *base)
    given(*change, *base)
    given(*change)
    seen(at(2026, 7, 1), at(2026, 7, 31), other)
    given(*base, *base, "BEGIN:VEVENT", "UID:s2", "DTSTART:20260701T090000Z", "END:VEVENT", where=plain)
    c("event_list_full")
    text(other)
    text(odd)
    given("BEGIN:VEVENT", "UID:odd", "DTSTART:20260701T090000", "END:VEVENT", where=odd)
    given("BEGIN:VEVENT", "UID:odd", "DTSTART:20260701T090000", "END:VEVENT", where=empty)
    given("BEGIN:VEVENT", "UID:none", "DTSTART:20260701T090000", "END:VEVENT", where=plain)


def demo(c):
    now = NOW
    calendars, events, people, rooms = (c(f"{x}_list_full") or [] for x in ("calendar", "event", "person", "resource"))
    first = min((e["start_time"] for e in events), default=now) - DAY
    for x in calendars:
        c("calendar_get_ics", calendar_sid=x["sid"])
        method, params, answer = c.log[-1]
        c.log[-1] = (method, params, re.sub(r"DTSTAMP:\w+", "DTSTAMP:", answer) if isinstance(answer, str) else answer)
        c("event_get_in_range", req={"calendar_sid": x["sid"], "start_time": first, "end_time": first + 800 * DAY})
    c("event_get_in_range", req={"start_time": now, "end_time": now + 60 * DAY})
    c("event_get_busy", req={"start_time": first, "end_time": first + 800 * DAY, "person_sids": [p["sid"] for p in people], "resource_sids": [r["sid"] for r in rooms]})
    c("event_get_due_reminders", req={"start_time": first, "end_time": first + 800 * DAY})
    for p in people:
        c("event_get_pending_invites", attendee=p["sid"])
        c("event_get_pending_invites", attendee=p["email"])
