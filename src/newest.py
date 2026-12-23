"""Newest first (Andrew, 23 Dec 2026): "Always the new info needs to be on top and the rest descending in that order as
otherwise it would not attract repeat visitors, and this applies to the whole website in all languages. That's the rule."

Dated lists are sorted here at build time, never by typed order. An item with no date stops the build.
A list of coming fixtures keeps the next match on top: it is what the reader needs first."""
import re, sys

MONTHS = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}


def day(text, year=2026):
    """(year, month, day) from '11 Dec 2026', 'Friday 4 December' or '2026-12-11'."""
    m = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", text)
    if m:
        return tuple(int(x) for x in m.groups())
    m = re.search(r"\b(\d{1,2}) (Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?(?: (\d{4}))?", text)
    if not m:
        sys.exit(f"Build stopped: a dated list has an item with no date: {text[:120]!r}")
    return int(m[3] or year), MONTHS[m[2].lower()], int(m[1])


def first(items, key=lambda x: x):
    """Items sorted by the date in key(item), newest first; the same day keeps its order."""
    return sorted(items, key=lambda x: day(key(x)), reverse=True)


def posts(html):
    """The 'From our LinkedIn' cards on the desk home, sorted by the date in their title."""
    a = html.index('<div class="ligrid">') + len('<div class="ligrid">')
    b = html.index("</div>", a)
    cards = re.findall(r'<a class="t li".*?</a>', html[a:b], re.S)
    if len(cards) != html[a:b].count("<a "):
        sys.exit("Build stopped: a LinkedIn card on the desk home is not in the usual form.")
    title = lambda c: re.search(r"<b>(.*?)</b>", c, re.S)[1]
    return html[:a] + "\n    " + "\n    ".join(first(cards, title)) + "\n    " + html[b:]
