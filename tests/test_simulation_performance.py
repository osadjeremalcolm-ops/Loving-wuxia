"""Reference comparisons and work bounds for the local deadline index."""

from fractions import Fraction as F
from unittest import TestCase
from unittest.mock import patch

from living_wuxia import Chronicle, Turning


def clocks():
    c = Chronicle()
    c.add_world("land", reading=3)
    c.add_world("bay", F(3, 2), parent="land", reading=10)
    c.add_world("shell", F(2, 3), parent="bay", reading=5)
    return c


def check(c, key, world, at, period=None, through=None):
    c.intervals.schedule(key, Turning(world, at, "Flood watch", "Is the ferry safe?",
                                      period, through))


class LocalDeadlines(TestCase):
    def compare(self, c, keys):
        """Exhaustively compare the next occurrence of every registered question."""
        waits = {}
        for key in keys:
            local = c.intervals.next_at(key)
            if local is not None:
                world = c.intervals.get(key).world
                waits[key] = c.reference_duration(world, max(0, local - c.reading(world)))
        due = sorted(k for k, delay in waits.items() if not delay)
        self.assertEqual(c.intervals.due(), tuple(due))
        for cap in (0, F(1, 3), 4, 10**20):
            first = min((cap, *waits.values()))
            questions = sorted(k for k, delay in waits.items() if delay == first)
            self.assertEqual(c.intervals.intersections(cap), (first, tuple(questions)))

    def test_nested_rate_change_reorders_a_tie_withdrawals_and_recurring_work(self):
        c = clocks()
        check(c, "quay", "land", 7, 4, 19)
        check(c, "raft", "bay", 16, 3, 31)
        check(c, "beacon", "shell", 9, 2, 19)
        check(c, "crew", "shell", 9)
        keys = ("quay", "raft", "beacon", "crew")
        self.assertEqual(c.intervals.intersections(4), (4, tuple(sorted(keys))))
        c.intervals.withdraw("crew", reason="No crew this season.")
        c.change_rate("bay", 3, "The inner tide quickens.")
        self.assertEqual(c.intervals.intersections(4), (2, ("beacon", "raft")))
        c.intervals.require_clear(2)
        with self.assertRaises(ValueError):
            c.intervals.require_clear(F(201, 100))
        c.advance(2)
        c.intervals.resolve("raft", "Departure delayed.")
        c.change_rate("land", F(2, 5), "The outer tide slows.")
        data = c.dumps()
        self.compare(c, keys)
        self.assertEqual(c.dumps(), data)
        copy = Chronicle.loads(data)
        for session in (c, copy):
            for _ in range(40):
                self.compare(session, keys)
                delay, due = session.intervals.intersections(10**20)
                if not due:
                    break
                session.advance(delay)
                # Resolve just one, sometimes leaving ties behind.
                session.intervals.resolve(due[-1], "Recorded the tide.")
            self.assertEqual(session.intervals.intersections(7), (7, ()))
        self.assertEqual(c.dumps(), copy.dumps())

    def test_overdue_dates_catch_up_one_period_at_a_time_even_after_reload(self):
        c = clocks()
        check(c, "rope", "land", 4, 1, 7)
        check(c, "fish", "land", 5, 1, 11)
        check(c, "tower", "shell", 8)
        check(c, "lantern", "bay", 16)
        keys = ("rope", "fish", "tower", "lantern")
        c.advance(4)
        self.assertEqual(c.intervals.due(), tuple(sorted(keys)))
        # Advance one repeated question ahead of an older, unanswered question.
        for _ in range(3):
            c.intervals.resolve("fish", "A shoal passes.")
            self.compare(c, keys)
        c = Chronicle.loads(c.dumps())
        self.compare(c, keys)
        for k in ("lantern", "rope", "rope", "tower", "rope", "rope"):
            c.intervals.resolve(k, "Noted.")
            self.compare(c, keys)
        self.assertEqual(c.intervals.intersections(3), (1, ("fish",)))

    def test_mass_withdrawal_compacts_stale_entries_and_releases_empty_clocks(self):
        c = clocks()
        keys = [f"pier/{i}" for i in range(150)]
        for i, key in enumerate(keys):
            check(c, key, "bay", 11 + i // 5)
        for key in keys[1:-1]:
            c.intervals.withdraw(key, reason="Ferry cancelled.")
        self.compare(c, keys)
        self.assertLessEqual(len(c.intervals._deadlines["bay"].heap), 4)
        c.intervals.withdraw(keys[0], reason="First boat cancelled too.")
        self.compare(c, keys)
        c.intervals.withdraw(keys[-1], reason="Last boat cancelled too.")
        self.assertFalse(c.intervals._deadlines)
        check(c, "new ferry", "bay", 11)
        self.assertEqual(c.intervals.intersections(1), (F(2, 3), ("new ferry",)))
        self.assertEqual(Chronicle.loads(c.dumps()).dumps(), c.dumps())

    def test_distant_questions_do_not_each_read_the_clock(self):
        c = clocks()
        for i in range(1_000):
            check(c, str(i), "bay" if i % 2 else "shell", 10**12 + i)
        check(c, "warn", "shell", 6)
        with patch.object(c, "reading", wraps=c.reading) as read:
            self.assertEqual(c.intervals.intersections(10**10), (1, ("warn",)))
            self.assertEqual(c.intervals.due(), ())
            c.intervals.require_clear(1)
            self.assertLessEqual(read.call_count, 6)
