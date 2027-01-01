"""Keeper queries preserve private and sometimes conflicting accounts of a tie."""

import unittest

from living_wuxia import Body, Chronicle, Community, Person, Place
from living_wuxia.social_network import SocialNetwork


class SocialNetworkTests(unittest.TestCase):
    def setUp(self):
        c = self.c = Chronicle()
        c.add_world("valley")
        c.add_world("grotto", 9, parent="valley")
        c.atlas.add_place("kiln", Place("valley", "Family kiln"))
        c.atlas.add_place("peak", Place("grotto", "Goose Peak"))
        for who in ("lin", "wu", "bo", "mei", "cao"):
            c.people.add_person(who, Person(who.title()), Body("Human", senses=("hearing",)),
                                place="peak" if who == "mei" else "kiln")
        self.net = SocialNetwork(c)

    def trust(self, who, toward):
        self.c.social.record(who, toward, "letters", "trusted", reason="Kept the seal intact.",
                             initiated_by=toward)

    def test_mutual_requires_the_same_aspect_and_can_require_the_same_view(self):
        c, net = self.c, self.net
        self.trust("lin", "wu")
        c.social.record("wu", "lin", "swordplay", "trusted", reason="Good control")
        self.assertEqual(net.contacts("lin", mutual=True), ())
        self.assertEqual(net.contacts("lin", view="trusted", mutual=True), ())
        c.social.record("wu", "lin", "letters", "reckless", reason="Mixed up two addresses")
        self.assertEqual(net.contacts("lin", mutual=True), ("wu",))
        self.assertEqual(net.contacts("lin", aspect="letters", view="trusted"), ("wu",))
        self.assertEqual(net.contacts("lin", aspect="letters", view="trusted", mutual=True), ())
        self.assertEqual(net.contacts("lin", view="reckless", incoming=True), ("wu",))
        self.trust("wu", "lin")
        link, = net.route("lin", "wu", max_hops=1, mutual=True, view="trusted").links
        self.assertEqual(link.evidence, c.social.history("lin", "wu"))
        self.assertEqual(link.reverse, (c.social.history("wu", "lin")[-1],))
        self.assertEqual(net.contacts("lin", view="reckless", incoming=True), ())

    def test_pair_keeps_both_memories_without_inventing_precedence(self):
        c, net = self.c, self.net
        self.assertIsNone(net.pair("lin", "wu").last_initiator)
        self.trust("lin", "wu")
        self.trust("wu", "lin")
        before = net.pair("lin", "wu")
        self.assertEqual(before.last_initiators, ("lin", "wu"))
        self.assertIsNone(before.last_initiator)
        c.advance(2)
        c.social.record("lin", "wu", "letters", "doubtful", reason="Cao found the broken seal",
                        initiated_by="cao")
        c.social.record("lin", "wu", "practice", "eager", reason="The old rivalry persists")
        after = net.pair("lin", "wu")
        self.assertEqual(after.last_initiator, "cao")
        self.assertEqual(after.outward.standing, {"letters": "doubtful", "practice": "eager"})
        self.assertEqual(after.inward.standing, {"letters": "trusted"})
        self.assertEqual(len(after.outward.history), 3)
        self.assertEqual(before.outward.standing, {"letters": "trusted"})
        after.outward.standing.clear()
        self.assertEqual(after, net.pair("lin", "wu"))

    def test_directed_routes_are_bounded_and_survive_cycles_and_ties(self):
        c, net = self.c, self.net
        for middle in ("wu", "bo"):
            self.trust("lin", middle)
            self.trust(middle, "lin")
            self.trust(middle, "mei")
        c.social.record("lin", "mei", "loyalty", "distrusted", reason="Changed banners")
        self.assertEqual(net.route("lin", "mei", max_hops=2).people, ("lin", "mei"))
        letters = dict(aspect="letters", view="trusted")
        self.assertIsNone(net.route("lin", "mei", max_hops=1, **letters))
        self.assertIsNone(net.route("mei", "lin", max_hops=4, **letters))
        self.assertIsNone(net.route("lin", "mei", max_hops=3, mutual=True, **letters))
        self.assertIsNone(net.route("lin", "cao", max_hops=100, **letters))
        path = net.route("lin", "mei", max_hops=2, **letters)
        self.assertEqual(path.people, ("lin", "bo", "mei"))
        self.assertEqual([(link.who, link.toward) for link in path.links],
                         [("lin", "bo"), ("bo", "mei")])
        c.social.record("bo", "mei", "letters", "doubtful", reason="An intercepted note")
        self.assertEqual(net.route("lin", "mei", max_hops=2, **letters).people,
                         ("lin", "wu", "mei"))
        self.assertEqual(path.links[1].evidence[0].view, "trusted")

    def test_common_contacts_depend_on_direction(self):
        net = self.net
        self.trust("lin", "bo")
        self.trust("wu", "bo")
        self.trust("mei", "lin")
        self.trust("mei", "wu")
        self.assertEqual(net.common("lin", "wu"), ("bo",))
        self.assertEqual(net.common("lin", "wu", incoming=True), ("mei",))
        self.assertEqual(net.common("lin", "wu", mutual=True), ())
        self.trust("bo", "lin")
        self.trust("bo", "wu")
        self.assertEqual(net.common("lin", "wu", mutual=True), ("bo",))
        self.assertEqual(net.common("lin", "wu", incoming=True), ("bo", "mei"))

    def test_old_opinions_remain_after_sleep_and_death(self):
        c, net = self.c, self.net
        self.trust("lin", "bo")
        self.trust("bo", "mei")
        c.people.set_state("bo", "dormant", reason="In meditation")
        self.assertEqual(net.contacts("lin", active_only=True), ())
        self.assertIsNone(net.route("lin", "mei", max_hops=2))
        c.people.set_state("bo", "active", reason="Left retreat")
        self.assertEqual(net.route("lin", "mei", max_hops=2).people, ("lin", "bo", "mei"))
        c.people.set_state("bo", "ended", reason="Died at home")
        self.assertIsNone(net.route("lin", "mei", max_hops=2))
        self.assertEqual(net.route("lin", "mei", max_hops=2, active_only=False).people,
                         ("lin", "bo", "mei"))
        self.assertEqual(net.contacts("lin"), ("bo",))

    def test_kinship_is_house_specific_and_does_not_decide_affection(self):
        c, net = self.c, self.net
        for key in ("clay", "reed"):
            c.people.add_community(key, Community(key.title()), reason="Two extended families")
        older = c.households.recognise("clay", "mei", "bo", "aunt", evidence="Adoption")
        c.households.recognise("clay", "mei", "cao", "aunt", evidence="Family rolls")
        self.assertEqual(net.pair("bo", "mei").kin, ())
        self.assertEqual(net.pair("bo", "mei", house="reed").kin, ())
        self.assertEqual(net.pair("bo", "mei", house="clay").kin, (older,))
        self.assertEqual(net.contacts("bo"), ())
        self.assertIsNone(net.route("mei", "bo", max_hops=1))
        self.trust("bo", "mei")
        c.households.recognise("clay", "mei", "bo", "aunt", accepted=False,
                               evidence="The court rejected the adoption")
        self.assertEqual(net.pair("bo", "mei", house="clay").kin, ())
        self.assertEqual(net.contacts("bo"), ("mei",))
        self.assertEqual(len(c.households.kin_history("clay", "mei", "bo", "aunt")), 2)

    def test_paths_across_worlds_cannot_broadcast_a_confidence_or_change_a_save(self):
        c, net = self.c, self.net
        self.trust("lin", "bo")
        self.trust("bo", "mei")
        c.social.confide("ash", "wu", "lin", "Hide the ring.", understood="Keep it quiet.",
                         source="Wu")
        c.scenes.pause("mei", "Snow blows in.", location="Goose Peak", awaiting="Stay here?")
        state = c.dumps()
        path = net.route("lin", "mei", max_hops=2)
        pair = net.pair("lin", "bo")
        self.assertEqual(c.known("bo"), ())
        self.assertEqual(c.known("mei"), ())
        self.assertIsNone(c.social.first_outside("ash"))
        self.assertEqual(c.dumps(), state)
        clone = Chronicle.loads(state)
        restored = SocialNetwork(clone)
        self.assertEqual(restored.route("lin", "mei", max_hops=2), path)
        self.assertEqual(restored.pair("lin", "bo"), pair)
        self.assertEqual(clone.dumps(), state)
        self.assertEqual(clone.scenes.inspect(), c.scenes.inspect())
        self.assertNotIn("ring", clone.scenes.inspect())
        self.assertNotIn("seal", clone.scenes.inspect())

    def test_input_validation(self):
        net = self.net
        for bad in (0, True, -1, 1.5, "2"):
            with self.subTest(bound=bad), self.assertRaises(ValueError):
                net.route("lin", "wu", max_hops=bad)
        for bad in (dict(active_only=1), dict(mutual="yes"), dict(incoming=None),
                    dict(view=""), dict(aspect=7)):
            with self.subTest(filters=bad), self.assertRaises(ValueError):
                net.contacts("lin", **bad)
        with self.assertRaises(KeyError):
            net.pair("lin", "wu", house="missing")
        with self.assertRaises(KeyError):
            net.contacts("missing")
        with self.assertRaises(ValueError):
            net.route("lin", "lin", max_hops=4)
