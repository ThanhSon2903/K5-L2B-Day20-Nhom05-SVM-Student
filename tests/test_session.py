import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from svmlab import session, synthetic
from svmlab.cvat_video import to_xml

POOL = [f"clip_{k:02d}" for k in range(1, 21)]


def export(path: Path, task_name: str, created: str | None) -> Path:
    v = synthetic.gold()
    v.name = task_name
    xml = to_xml(v)
    if created:
        xml = xml.replace("<mode>", f"<created>{created}</created><mode>", 1)
    path.write_text(xml, encoding="utf-8")
    return path


class TestSeed(unittest.TestCase):
    def test_deterministic_and_case_insensitive(self):
        self.assertEqual(session.team_seed("n03", " abc123 "), session.team_seed("N03", "ABC123"))
        self.assertEqual(session.session_tag("abc123"), session.session_tag("ABC123"))

    def test_code_changes_seed(self):
        self.assertNotEqual(session.team_seed("N03", "ABC123"), session.team_seed("N03", "ABC124"))
        self.assertNotEqual(session.team_seed("N03", "ABC123"), session.team_seed("N04", "ABC123"))

    def test_rejects_bad_ids(self):
        for bad in ("", "ab", "x" * 25, "a b c", "N03;rm"):
            with self.assertRaises(ValueError):
                session.team_seed(bad, "ABC123")


class TestAssign(unittest.TestCase):
    def test_shape_and_disjoint(self):
        a = session.assign("N03", "ABC123", POOL)
        clips = [a["overlap"], *a["private"], *a["stretch"]]
        self.assertEqual(len(a["private"]), 6)
        self.assertEqual(len(a["stretch"]), 2)
        self.assertEqual(len(set(clips)), 9)
        self.assertTrue(set(clips) <= set(POOL))

    def test_overlap_shared_by_session(self):
        overlaps = {session.assign(f"N{k:02d}", "ABC123", POOL)["overlap"] for k in range(1, 9)}
        self.assertEqual(len(overlaps), 1)

    def test_assignment_depends_on_code(self):
        a = session.assign("N03", "ABC123", POOL)
        b = session.assign("N03", "XYZ789", POOL)
        self.assertNotEqual((a["overlap"], a["private"]), (b["overlap"], b["private"]))

    def test_pool_order_irrelevant(self):
        self.assertEqual(session.assign("N03", "ABC123", POOL), session.assign("N03", "ABC123", POOL[::-1]))

    def test_pool_specs(self):
        self.assertEqual(session.load_pool("20"), POOL)
        with self.assertRaises(ValueError):
            session.load_pool("5")
        with tempfile.TemporaryDirectory() as d:
            for c in POOL[:10]:
                (Path(d) / f"{c}.mp4").write_bytes(b"")
            (Path(d) / "notes.txt").write_text("x")
            self.assertEqual(session.load_pool(d), POOL[:10])
            lst = Path(d) / "list.txt"
            lst.write_text("# pool\n" + "\n".join(POOL[:9]) + "\n", encoding="utf-8")
            self.assertEqual(session.load_pool(str(lst)), POOL[:9])


class TestVerify(unittest.TestCase):
    def test_clip_name_boundaries(self):
        self.assertEqual(session.clip_of("clip_10-160209", ["clip_1", "clip_10"]), "clip_10")
        self.assertEqual(session.clip_of("CLIP_1-160209", ["clip_1", "clip_10"]), "clip_1")
        self.assertIsNone(session.clip_of("clip_11-160209", ["clip_1"]))
        self.assertIsNone(session.clip_of("clip_01a-1", ["clip_01"]))
        self.assertEqual(session.clip_of("n03_clip_01_an", ["clip_01"]), "clip_01")

    def test_verify_resolves_against_full_pool(self):
        a = {"team": "N03", "session_tag": "x", "overlap": "clip_01", "private": ["clip_02"], "stretch": []}
        with tempfile.TemporaryDirectory() as d:
            f = export(Path(d) / "n03_x_an.xml", "clip_01_extra-1", None)
            rows = session.verify(a, [str(f)], None, ["clip_01", "clip_01_extra", "clip_02"])
        self.assertIsNone(rows[0]["clip"])
        self.assertIn("clip_01_extra", rows[0]["problems"][0])

    def test_naive_created_is_vietnam_time(self):
        a = session.assign("N03", "ABC123", POOL)
        after = session.parse_after("2026-12-05 14:00")
        with tempfile.TemporaryDirectory() as d:
            before = export(Path(d) / "a.xml", a["overlap"], "2026-12-05 13:30:00")
            later = export(Path(d) / "b.xml", a["private"][0], "2026-12-05 14:30:00")
            rows = session.verify(a, [str(before), str(later)], after)
        self.assertIn("trước giờ", rows[0]["problems"][0])
        self.assertEqual(rows[1]["problems"], [])

    def test_cli_verify_missing_clips_and_bad_out(self):
        a = session.assign("N03", "ABC123", POOL)
        with tempfile.TemporaryDirectory() as d:
            ok = export(Path(d) / "ov.xml", a["overlap"], "2026-12-05 07:30:00+00:00")
            base = ["verify", "--team", "N03", "--code", "ABC123", "--pool", "20"]
            self.assertEqual(session.main(base + ["--out", str(Path(d) / "r.md"), str(ok)]), 1)
            self.assertIn(a["private"][0], (Path(d) / "r.md").read_text(encoding="utf-8"))
            self.assertEqual(session.main(["assign", "--team", "N03", "--code", "ABC123", "--pool", "20",
                                           "--out", d]), 2)

    def test_verify_flags_wrong_clip_and_early_task(self):
        a = session.assign("N03", "ABC123", POOL)
        wrong = next(c for c in POOL if c not in [a["overlap"], *a["private"], *a["stretch"]])
        after = datetime(2026, 12, 5, 7, 0, tzinfo=timezone.utc)  # 14:00 giờ VN
        with tempfile.TemporaryDirectory() as d:
            ok = export(Path(d) / "n03_ov_an.xml", f"{a['overlap']}-160209", "2026-12-05 07:30:00.1+00:00")
            early = export(Path(d) / "n03_p1_an.xml", f"{a['private'][0]}-1", "2026-12-04 10:00:00+00:00")
            other = export(Path(d) / "n03_x_an.xml", f"{wrong}-1", "2026-12-05 08:00:00+00:00")
            nodate = export(Path(d) / "n03_p2_an.xml", a["private"][1], None)
            rows = session.verify(a, [str(ok), str(early), str(other), str(nodate)], after)
        self.assertEqual(rows[0]["problems"], [])
        self.assertEqual(rows[0]["role"], "overlap")
        self.assertIn("trước giờ", rows[1]["problems"][0])
        self.assertIsNone(rows[2]["clip"])
        self.assertIn("meta/task/created", rows[3]["problems"][0])

    def test_cli_assign(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "session.md"
            rc = session.main(["assign", "--team", "N03", "--code", "ABC123", "--pool", "20", "--out", str(out)])
            self.assertEqual(rc, 0)
            text = out.read_text(encoding="utf-8")
            self.assertIn(session.session_tag("ABC123"), text)
            self.assertNotIn("ABC123", text)
        self.assertEqual(session.main(["assign", "--team", "N03", "--code", "a", "--pool", "20"]), 2)


if __name__ == "__main__":
    unittest.main()


class TestSolo(unittest.TestCase):
    def test_solo_requires_overlap_and_first_three_private(self):
        group = session.assign("C017", "ABC123", POOL)
        solo = session.assign("C017", "ABC123", POOL, solo=True)
        self.assertEqual({k: group[k] for k in ("overlap", "private", "stretch")},
                         {k: solo[k] for k in ("overlap", "private", "stretch")})
        self.assertEqual(session.required_clips(solo), [solo["overlap"], *solo["private"][:3]])
        self.assertEqual(len(session.required_clips(group)), 7)
        rows = [{"clip": c} for c in session.required_clips(solo)]
        self.assertEqual(session.missing_clips(solo, rows), [])
        self.assertEqual(session.missing_clips(group, rows), group["private"][3:])

    def test_solo_markdown_feeds_gold_qc_scope(self):
        from svmlab import gold_compare
        solo = session.assign("C017", "ABC123", POOL, solo=True)
        md = session.assignment_markdown(solo)
        self.assertIn("- Hình thức: cá nhân", md)
        self.assertIn("(tùy chọn khi làm cá nhân)", md)
        self.assertEqual(gold_compare.qc_clips_from_session(md), [c.casefold() for c in session.required_clips(solo)])
        group_md = session.assignment_markdown(session.assign("N03", "ABC123", POOL))
        self.assertEqual(len(gold_compare.qc_clips_from_session(group_md)), 7)

    def test_cli_solo_flag(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "session.md"
            self.assertEqual(session.main(["assign", "--team", "C017", "--code", "ABC123", "--pool", "20",
                                           "--solo", "--out", str(out)]), 0)
            self.assertIn("Cá nhân: C017", out.read_text(encoding="utf-8"))
