"""Run with: python -m unittest"""
import contextlib, io, unittest

from build import one_per_person, update_roster
from links import parse_links, possible_duplicates

D, T, D2, T2 = "discord:1", "twitch:1", "discord:2", "twitch:2"
LINKS = parse_links(f"{D} {T}  # a note")
FOX = {"name": "Fox", "avatar": "d.png"}


def person(name, joined): return {"name": name, "avatar": f"{name}.png", "joined": joined}
def twitch(*kinds, uid="1"): return [(f"t{i}", k, uid, "fox_tv", "r", f"e{i}") for i, k in enumerate(kinds)], {uid: "t.png"}, None, None


class Links(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(LINKS, {D: {D, T}, T: {D, T}})
        self.assertEqual(parse_links(None), {})
        self.assertEqual(parse_links(f"{D} {T}\r\n{D} {T2}")[T], {D, T, T2})

    def test_bad_lines_are_skipped_without_showing_them(self):
        log = io.StringIO()
        with contextlib.redirect_stdout(log): got = parse_links(f"{D}\nFox twitch:9\n{D2} {T2}")
        self.assertEqual(set(got), {D2, T2})
        self.assertIn("line 1", log.getvalue()); self.assertNotIn("twitch:9", log.getvalue())

    def test_similar_names_are_suggested_until_linked(self):
        m = {D: person("Red fox", "1"), T: person("red_fox__", "1"), D2: person("Wolf", "1"), T2: person("Badger", "1")}
        self.assertEqual(possible_duplicates(m, {}), [(D, T)])
        self.assertEqual(possible_duplicates(m, LINKS), [])


class Wall(unittest.TestCase):
    def test_linked_accounts_share_one_spot(self):
        m = {D: person("Fox", "2"), T: person("fox_tv", "1"), T2: person("Fox", "3")}
        self.assertEqual(dict(one_per_person(m, LINKS, set())), {D: {**m[D], "joined": "1"}, T2: m[T2]})
        self.assertEqual(len(one_per_person(m, {}, set())), 3)  # same name, not linked: nobody is merged

    def test_blocking_one_account_blocks_the_person(self):
        m = {D: person("Fox", "2"), T: person("fox_tv", "1")}
        for b in (D, T, "fox", "fox_tv"): self.assertEqual(one_per_person(m, LINKS, {b}), [])
        self.assertEqual(one_per_person({D: m[D]}, LINKS, {T}), [])


class Leaving(unittest.TestCase):
    def both(self): return {"members": {D: person("Fox", "1"), T: person("fox_tv", "1")}}
    def on(self, r): return set(r["members"])

    def test_removing_the_reaction_removes_both(self):
        self.assertEqual(self.on(update_roster(self.both(), {}, None, "9", LINKS)), set())

    def test_twitch_leave_removes_both_and_sticks_until_they_react_again(self):
        r = update_roster(self.both(), {D: FOX}, twitch("leave"), "9", LINKS); self.assertEqual(self.on(r), set())
        update_roster(r, {D: FOX}, twitch(), "10", LINKS); self.assertEqual(self.on(r), set())
        update_roster(r, None, None, "11", LINKS); self.assertEqual(self.on(r), set())
        update_roster(r, {}, twitch(), "12", LINKS); self.assertEqual(r["left"], {})
        update_roster(r, {D: FOX}, twitch(), "13", LINKS); self.assertEqual(self.on(r), {D})

    def test_twitch_leave_works_for_someone_who_only_reacted(self):
        r = update_roster({"members": {D: person("Fox", "1")}}, {D: FOX}, twitch("leave"), "9", LINKS)
        self.assertEqual(self.on(r), set())

    def test_redeeming_join_again_brings_them_back(self):
        r = update_roster(self.both(), {D: FOX}, twitch("leave"), "9", LINKS)
        update_roster(r, {D: FOX}, twitch("join"), "10", LINKS)
        self.assertEqual(self.on(r), {D, T}); self.assertEqual(r["left"], {})

    def test_unlinked_accounts_leave_separately(self):
        self.assertEqual(self.on(update_roster(self.both(), {D: FOX}, twitch("leave"), "9")), {D})
        self.assertEqual(self.on(update_roster(self.both(), {}, twitch(), "9")), {T})


if __name__ == "__main__":
    unittest.main()
