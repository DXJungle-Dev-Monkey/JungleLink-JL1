# SPDX-License-Identifier: GPL-3.0-or-later
# DX Jungle (https://dxjungle.nl) & Dev-Monkey • see NOTICE
"""JL5 public room (public1): validate the JSON examples in PROTOCOL.md.

No crypto, no auth: the public room is connect/list/read/post over the
ether with claimed identities. This test only pins the wire shapes so
app, gateway and spec cannot silently drift apart.
"""
import json
import re
import unittest
from pathlib import Path

PROTOCOL = (Path(__file__).parent / "PROTOCOL.md").read_text(encoding="utf-8")
BBS = PROTOCOL.split("## BBS frames (JL5)", 1)[1].split("## Handheld profile", 1)[0]
EXAMPLES = [json.loads(line) for block in re.findall(r"```json\n(.*?)```", BBS, re.S)
            for line in block.strip().splitlines() if line.strip()]
SID = re.compile(r"^[0-9a-f]{16}$")
IDENTITY = re.compile(r"^[A-Z0-9]+(-(1[0-5]|[1-9]))?$")
ERROR_CODES = {"rate_limited", "too_long", "unknown_session", "busy"}


class TestPublicRoomExamples(unittest.TestCase):
    def by_op(self, op):
        return [e for e in EXAMPLES if e.get("op") == op]

    def test_examples_exist(self):
        for op in ("connect", "welcome", "cmd", "resp", "error"):
            self.assertTrue(self.by_op(op), op)

    def test_all_v2(self):
        for e in EXAMPLES:
            self.assertEqual(e["v"], 2, e)

    def test_connect(self):
        (c,) = self.by_op("connect")
        self.assertRegex(c["id"], IDENTITY)   # full identity incl. SSID
        self.assertRegex(c["gw"], IDENTITY)
        self.assertIn("public1", c["caps"])
        self.assertNotIn("auth1", c["caps"])  # reserved for later, not now

    def test_welcome(self):
        (w,) = self.by_op("welcome")
        self.assertRegex(w["sid"], SID)
        self.assertRegex(w["gw"], IDENTITY)
        self.assertIsInstance(w["station"], str)
        self.assertIsInstance(w["text"], str)
        self.assertIsInstance(w["more"], bool)

    def test_commands(self):
        cmds = self.by_op("cmd")
        ctrs = [c["ctr"] for c in cmds]
        self.assertEqual(ctrs, sorted(ctrs))
        self.assertEqual(ctrs[0], 1)
        self.assertEqual(len(set(ctrs)), len(ctrs))  # strictly increasing
        verbs = {c["cmd"].split(" ", 1)[0] for c in cmds}
        self.assertEqual(verbs, {"LIST", "READ", "POST", "MORE", "BYE"})
        for c in cmds:
            self.assertRegex(c["sid"], SID)

    def test_responses_echo_ctr(self):
        cmd_ctrs = {c["ctr"] for c in self.by_op("cmd")}
        for r in self.by_op("resp"):
            self.assertRegex(r["sid"], SID)
            self.assertIn(r["ctr"], cmd_ctrs)
            self.assertIsInstance(r["more"], bool)
            self.assertIsInstance(r["text"], str)

    def test_error_codes(self):
        for e in self.by_op("error"):
            self.assertIn(e["code"], ERROR_CODES)
            self.assertIsInstance(e["text"], str)

    def test_no_auth_required_in_spec(self):
        # The public room must not demand login/pairing/grant before TX.
        for phrase in ("no internet, no", "Identity is a claim, not proof",
                       "auth1", "never a silent fallback"):
            self.assertIn(phrase, BBS)


if __name__ == "__main__":
    unittest.main()
