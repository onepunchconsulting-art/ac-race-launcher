"""Tests for ac-race's content scan and race.ini writer, on a fake game folder.

Run:  python3 -m unittest discover -s tests      (no game, no Steam, no Qt needed)
"""
import json, os, subprocess, sys, tempfile, unittest
from importlib.machinery import SourceFileLoader
from importlib.util import module_from_spec, spec_from_loader
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def make_game(tmp):
    c = Path(tmp) / "game/content"
    # track with one layout in ui/ and one with layouts in ui/<layout>/
    (c / "tracks/simple/ui").mkdir(parents=True)
    (c / "tracks/simple/ui/ui_track.json").write_text(
        '﻿{"name": "Simple\tTrack", "pitboxes": "6"}', encoding="utf-8")  # BOM + raw tab
    for lay, pits in (("gp", 20), ("short", 4)):
        (c / f"tracks/multi/ui/{lay}").mkdir(parents=True)
        (c / f"tracks/multi/ui/{lay}/ui_track.json").write_text(
            json.dumps({"name": f"Multi {lay}", "pitboxes": pits}))
    # complete car with two skins, and an incomplete one (no data.acd) that must be skipped
    car = c / "cars/car_a"
    (car / "ui").mkdir(parents=True)
    (car / "ui/ui_car.json").write_text(json.dumps({"name": "Car A"}))
    (car / "data.acd").write_bytes(b"x")
    for sk in ("red", "blue"):
        (car / "skins" / sk).mkdir(parents=True)
    (c / "cars/broken/ui").mkdir(parents=True)
    (c / "cars/broken/ui/ui_car.json").write_text("{}")
    return Path(tmp) / "game", Path(tmp) / "cfg"


def load(game, cfg):
    os.environ["AC_GAME_DIR"], os.environ["AC_CFG_DIR"] = str(game), str(cfg)
    spec = spec_from_loader("ac_race", SourceFileLoader("ac_race", str(ROOT / "ac-race")))
    m = module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def ini(text):
    """race.ini → {section: {key: value}} (keys repeat per section, last wins)."""
    out, sec = {}, None
    for line in text.replace("\r\n", "\n").splitlines():
        if line.startswith("["):
            sec = out.setdefault(line.strip("[]"), {})
        elif "=" in line and sec is not None:
            k, v = line.split("=", 1)
            sec[k] = v
    return out


class Core(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ac = load(*make_game(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_tracks_and_layouts(self):
        self.assertEqual(self.ac.tracks(), [("multi:gp", "Multi gp", 20),
                                            ("multi:short", "Multi short", 4),
                                            ("simple", "Simple\tTrack", 6)])

    def test_only_complete_cars(self):
        self.assertEqual(self.ac.cars(), [("car_a", "Car A")])

    def test_race_with_ai_and_player_skin(self):
        r = ini(self.ac.build_race_ini("multi:gp", "car_a", "race", n_ai=3, laps=7, skin="red"))
        self.assertEqual((r["RACE"]["TRACK"], r["RACE"]["CONFIG_TRACK"]), ("multi", "gp"))
        self.assertEqual(r["RACE"]["CARS"], "4")
        self.assertEqual(r["SESSION_0"]["TYPE"], "3")
        self.assertEqual(r["SESSION_0"]["STARTING_POSITION"], "4")   # player starts last
        self.assertEqual(r["CAR_0"]["SKIN"], "red")
        self.assertEqual(r["CAR_0"]["MODEL"], "-")                    # "-" = player car
        self.assertEqual(r["CAR_1"]["AI"], "1")

    def test_practice_has_no_ai(self):
        r = ini(self.ac.build_race_ini("simple", "car_a", "practice", n_ai=5))
        self.assertEqual(r["RACE"]["CARS"], "1")
        self.assertNotIn("CAR_1", r)

    def test_crlf_line_endings(self):
        s = self.ac.build_race_ini("simple", "car_a", "hotlap")
        self.assertNotIn("\n", s.replace("\r\n", ""))


class Ini(unittest.TestCase):
    """controls.ini is edited in place: only the named values may change."""
    TEXT = ("\r\n[HEADER]\r\nINPUT_METHOD=X360\r\n\r\n[KEYBOARD]\r\nGAS=0x26 ; Up \r\n"
            "MOUSE_STEER=0\r\n\r\n[X360]\r\nSTEER_GAMMA=2.0\r\n")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ac = load(*make_game(self.tmp.name))

    def tearDown(self):
        self.tmp.cleanup()

    def test_get_strips_comment(self):
        self.assertEqual(self.ac.ini_get(self.TEXT, "KEYBOARD", "GAS"), "0x26")
        self.assertIsNone(self.ac.ini_get(self.TEXT, "KEYBOARD", "NOPE"))

    def test_no_change_is_byte_identical(self):
        self.assertEqual(self.ac.ini_set(self.TEXT, {}), self.TEXT)

    def test_set_keeps_comments_crlf_and_other_keys(self):
        out = self.ac.ini_set(self.TEXT, {"HEADER": {"INPUT_METHOD": "KEYBOARD"},
                                          "KEYBOARD": {"GAS": "0x57"},
                                          "X360": {"RUMBLE_INTENSITY": "0.5"}})
        self.assertEqual(out, "\r\n[HEADER]\r\nINPUT_METHOD=KEYBOARD\r\n\r\n[KEYBOARD]\r\n"
                              "GAS=0x57 ; Up \r\nMOUSE_STEER=0\r\n\r\n[X360]\r\n"
                              "STEER_GAMMA=2.0\r\nRUMBLE_INTENSITY=0.5\r\n")


class Wrapper(unittest.TestCase):
    """--wrap must swap the stock launcher for acs.exe and keep the rest of Steam's command."""

    def test_skip_once_swaps_launcher(self):
        with tempfile.TemporaryDirectory() as home:
            env = dict(os.environ, HOME=home)
            flag = Path(home) / ".cache/ac-race/skip-once"
            flag.parent.mkdir(parents=True)
            flag.touch()   # pretend the menu window just ran → no window here
            out = subprocess.run([sys.executable, str(ROOT / "ac-race-gui"), "--wrap",
                                  "echo", "proton", "run", "/g/AssettoCorsa.exe"],
                                 env=env, capture_output=True, text=True, timeout=30)
            self.assertEqual(out.stdout.strip(), "proton run /g/acs.exe")
            self.assertFalse(flag.exists())


if __name__ == "__main__":
    unittest.main()
