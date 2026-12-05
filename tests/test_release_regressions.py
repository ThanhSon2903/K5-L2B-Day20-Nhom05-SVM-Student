import csv
import tempfile
import unittest
import xml.etree.ElementTree as ET
from contextlib import redirect_stderr, redirect_stdout
from datetime import timezone
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from svmlab import check_tracks, cvat_video, gold_compare, iaa_video, make_clips, prelabel_acceptance, session, synthetic
from svmlab.cvat_video import CvatFormatError, Video, write


class ReleaseRegressionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def exports(self, first_name, second_name, first_clip, second_clip, empty=False):
        paths = [self.root / first_name, self.root / second_name]
        for path, name in zip(paths, [first_clip, second_clip]):
            video = Video(name, 1280, 720, 50) if empty else synthetic.gold()
            video.name = name
            write(video, path)
        return [str(p) for p in paths]

    def set_export_source(self, path, name):
        tree = ET.parse(path)
        task = tree.find("meta/task")
        source = task.find("source")
        if source is None:
            source = ET.SubElement(task, "source")
        source.text = name
        tree.write(path, encoding="utf-8")

    def qc(self, rows):
        path = self.root / "qc.csv"
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=gold_compare.QC_COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
        return gold_compare.read_qc(str(path))

    def test_incomplete_severe_row_cannot_release(self):
        rows = [dict(label_id=str(i), clip="clip_01", frame=i%50, track_id=i//50, label="lane") for i in range(60)]
        rows[0]["severity"] = "nặng"
        result = self.qc(rows)
        self.assertEqual(len(result.unknown_severity), 1)
        self.assertNotEqual(gold_compare.decide(result.n_checked, result.severe, result.major,
                                                result.ambiguous_pending, len(result.unknown_severity)).verdict, "Release")

    def test_qc_counts_physical_labels_despite_different_label_ids(self):
        rows = [dict(label_id=str(i), clip="clip_01", frame=0, track_id=0, label="traffic_light") for i in range(60)]
        rows[-1].update(qc_code="QCV-22", severity="chính", rule_id="R-LIGHT-01", ambiguous_pending="yes")
        result = self.qc(rows)
        self.assertEqual((result.n_checked, result.major, result.ambiguous_pending), (1, 1, 1))

    def test_same_label_id_cannot_refer_to_two_physical_labels(self):
        rows = [dict(label_id="L1", clip="clip_01", frame=f, track_id=0, label="lane") for f in (0, 1)]
        result = self.qc(rows)
        self.assertEqual(len(result.unknown_severity), 1)

    def test_unknown_qc_code_and_wrong_video_severity_block_release(self):
        for code, severity, expected in (("QCV-22", "chính", "Rework"), ("QCV-22", "nhẹ", "Kiểm thêm"),
                                         ("QCV-99", "nhẹ", "Kiểm thêm")):
            with self.subTest(code=code, severity=severity):
                rows = [dict(label_id=str(i), clip="clip_01", frame=i % 50, track_id=i // 50, label="traffic_light")
                        for i in range(60)]
                for row in rows[:4]:
                    row.update(qc_code=code, severity=severity, rule_id="R-LIGHT-01")
                qc = self.qc(rows)
                decision = gold_compare.decide(qc.n_checked, qc.severe, qc.major, qc.ambiguous_pending,
                                               len(qc.unknown_severity))
                self.assertEqual(decision.verdict, expected)

    def test_iaa_and_gold_reject_wrong_clip_even_when_geometry_matches(self):
        pairs = [
            self.exports("N03_clip_01_gold.xml", "N03_clip_02_an.xml", "clip_01", "clip_02"),
            self.exports("N03_clip_01_gold.xml", "N03_clip_01_an.xml", "clip_01", "clip_01_extra"),
        ]
        for paths in pairs:
            with self.subTest(paths=paths):
                with self.assertRaises(CvatFormatError):
                    iaa_video.analyse(paths)
                with self.assertRaises(CvatFormatError):
                    gold_compare.compare_to_gold(paths[0], [paths[1]])

    def test_iaa_and_gold_accept_matching_tasks_with_a_shared_generic_video_name(self):
        paths = self.exports("N03_clip_07_an.xml", "N03_clip_07_binh.xml", "clip_07", "clip_07")
        for path in paths:
            self.set_export_source(path, "blurred_part3.mp4")
        self.assertEqual(iaa_video.analyse(paths)["pairs"][0]["micro_f1"], 1)
        self.assertEqual(gold_compare.compare_to_gold(paths[0], paths[1:])[0]["micro_f1"], 1)

    def test_iaa_accepts_same_video_filename_in_local_path_and_escaped_url(self):
        paths = self.exports("N03_clip_07_an.xml", "N03_clip_07_binh.xml", "clip_07", "clip_07")
        self.set_export_source(paths[0], r"C:\fixture\blurred part3.mp4")
        self.set_export_source(paths[1], "https://example.invalid/videos/blurred%20part3.mp4?ref=fixture")
        self.assertEqual(iaa_video.analyse(paths)["pairs"][0]["micro_f1"], 1)
        for path in map(Path, paths):
            self.assertTrue(cvat_video.scrub_export(path))
            self.assertEqual(ET.parse(path).findtext("meta/task/source"), "blurred part3.mp4")
            self.assertFalse(cvat_video.scrub_export(path))

    def test_same_clip_rejects_different_video_filenames_even_when_tasks_match(self):
        paths = self.exports("N03_clip_07_an.xml", "N03_clip_07_binh.xml", "clip_07", "clip_07")
        for path, extension in zip(paths, ("mp4", "mov")):
            self.set_export_source(path, f"clip_07.{extension}")
        with self.assertRaisesRegex(CvatFormatError, "tên video nguồn khác nhau"):
            iaa_video.analyse(paths)
        with self.assertRaisesRegex(CvatFormatError, "tên video nguồn khác nhau"):
            gold_compare.compare_to_gold(paths[0], paths[1:])

    def test_same_clip_different_task_suffixes_is_valid(self):
        paths = self.exports("N03_clip_01_gold.xml", "N03_clip_01_an.xml", "clip_01-123", "N03_clip_01_an")
        self.assertEqual(iaa_video.analyse(paths)["pairs"][0]["micro_f1"], 1)

    def test_same_clip_with_underscore_in_team_id(self):
        paths = self.exports("L3_N03_clip_01_gold.xml", "L3_N03_clip_01_an.xml",
                             "clip_01", "L3_N03_clip_01_an")
        self.assertEqual(iaa_video.analyse(paths)["pairs"][0]["micro_f1"], 1)

    def test_wrong_clip_in_task_cannot_hide_behind_unstructured_filename(self):
        paths = self.exports("N03_clip_01_gold.xml", "other.xml", "clip_02", "clip_02")
        with self.assertRaises(CvatFormatError):
            iaa_video.analyse(paths)

    def test_empty_iaa_does_not_score_perfect(self):
        paths = self.exports("N03_clip_01_an.xml", "N03_clip_01_binh.xml", "clip_01", "clip_01", empty=True)
        self.assertIsNone(iaa_video.analyse(paths)["pairs"][0]["micro_f1"])

    def test_duplicate_xml_path_and_annotator_are_rejected(self):
        a, b = self.exports("N03_clip_01_an.xml", "N03_clip_01_binh.xml", "clip_01", "clip_01")
        with self.assertRaises(CvatFormatError):
            iaa_video.analyse([a, a])
        with self.assertRaises(CvatFormatError):
            gold_compare.compare_to_gold(a, [a])
        other_folder = self.root / "v1"
        other_folder.mkdir()
        other_a = other_folder / Path(a).name
        other_a.write_bytes(Path(b).read_bytes())
        with self.assertRaises(CvatFormatError):
            gold_compare.compare_to_gold(b, [a, str(other_a)])

    def test_cvat_task_copied_under_another_alias_is_rejected(self):
        pairs = self.exports("N03_clip_01_an.xml", "N03_clip_01_binh.xml", "clip_01", "clip_01")
        for path in map(Path, pairs):
            tree = ET.parse(path)
            ET.SubElement(tree.find("meta/task"), "id").text = "42"
            tree.write(path, encoding="utf-8")
        with self.assertRaises(CvatFormatError):
            iaa_video.analyse(pairs)

    def test_prelabel_reports_only_reviewed_model_tracks(self):
        pre = synthetic.model_prelabel()
        corrected = pre.copy()
        target = pre.tracks[0].id
        report = prelabel_acceptance.analyse(pre, corrected, reviewed_ids={target})
        self.assertEqual(report["counts"]["accept"], 1)
        self.assertEqual(report["reviewed_prelabel_tracks"], 1)
        self.assertEqual(report["rates_over_prelabel_tracks"]["accept"], 1)
        self.assertEqual(report["prelabel_tracks"], len(pre.tracks))
        with self.assertRaises(ValueError):
            prelabel_acceptance.analyse(pre, corrected, reviewed_ids={max(t.id for t in pre.tracks) + 10})

    def test_same_object_with_new_class_and_reindexed_id_is_an_edit(self):
        pre = synthetic.model_prelabel()
        corrected = pre.copy()
        new = corrected.track(99)
        new.id = 15
        new.label = "traffic_light"
        report = prelabel_acceptance.analyse(pre, corrected, reviewed_ids={99})
        self.assertEqual(report["counts"], dict(accept=0, edit=1, delete=0, missed=0))
        self.assertIn("lớp", report["rows"][0]["reasons"])

    def test_flicker_reports_blip_location_after_real_transition(self):
        track = synthetic.gold().track(3).copy()
        sequence = ["red"]*4 + ["green"]*4 + ["red"] + ["green"]*4
        track.shapes = {i: track.shapes[i] for i in range(len(sequence))}
        for i, color in enumerate(sequence):
            track.shapes[i].attributes["color"] = color
        finding, = check_tracks.check_flicker(track, 3)
        self.assertEqual(finding.frame, 8)
        self.assertIn("2 lần", finding.detail)

    def test_cvat_timestamps_fractional_and_utc(self):
        for value, usec in [("2026-12-05T07:30:00.1+00:00", 100000), ("2026-12-05T07:30:00Z", 0)]:
            xml = f"<annotations><meta><task><created>{value}</created></task></meta></annotations>".encode()
            created = session.task_created(xml)
            self.assertIsNotNone(created)
            self.assertEqual(created.microsecond, usec)
            self.assertEqual(created.tzinfo, timezone.utc)
            self.assertEqual(session.parse_after(value), created)

    def test_manifest_prevents_assignment_from_partial_pool(self):
        pool = self.root / "pool.txt"
        names = session.load_pool("9")
        pool.write_text("\n".join(names), encoding="utf-8")
        clips = self.root / "clips"
        clips.mkdir()
        for name in names[:-1]:
            (clips/f"{name}.mp4").touch()
        out = self.root/"session.md"
        argv=["assign","--team","N03","--code","TEST","--pool",str(pool),"--clips-dir",str(clips),"--out",str(out)]
        err=StringIO()
        with redirect_stdout(StringIO()), redirect_stderr(err):
            self.assertEqual(session.main(argv), 2)
        self.assertIn(names[-1],err.getvalue())
        self.assertFalse(out.exists())
        (clips/f"{names[-1]}.mp4").touch()
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(session.main(argv), 0)
        self.assertIn("SHA",out.read_text(encoding="utf-8"))

    def test_verify_accepts_export_directory_on_windows_and_unix(self):
        a=session.assign("N03","TEST",session.load_pool("9"))
        export=self.root/"cvat_export"/"v1"
        export.mkdir(parents=True)
        for clip in (a["overlap"], *a["private"]):
            write(Video(clip,1280,720,50), export/f"N03_{clip}_an.xml")
        argv=["verify","--team","N03","--code","TEST","--pool","9",str(export.parent)]
        with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            self.assertEqual(session.main(argv), 0)

    def test_verify_flags_task_and_filename_disagreement(self):
        pool = session.load_pool("9")
        assignment = session.assign("N03", "TEST", pool)
        clip, other = assignment["overlap"], assignment["private"][0]
        export = self.root / f"N03_{other}_an.xml"
        write(Video(clip, 1280, 720, 50), export)
        row, = session.verify(assignment, [str(export)], pool=pool)
        self.assertIsNone(row["clip"])
        self.assertIn(other, row["problems"][0])

    def test_session_checks_task_when_source_does_not_name_a_pool_clip(self):
        pool = session.load_pool("9")
        a = session.assign("N03", "TEST", pool)
        clip, other = a["overlap"], a["private"][0]
        paths = self.exports(f"N03_{clip}_an.xml", f"N03_{clip}_binh.xml", clip, other)
        for path in paths:
            self.set_export_source(path, "blurred_part3.mp4")
        valid, mismatch = session.verify(a, paths, pool=pool)
        self.assertEqual(valid["clip"], clip)
        self.assertEqual(valid["problems"], [])
        self.assertIsNone(mismatch["clip"])
        self.assertIn(other, mismatch["problems"][0])

    def test_export_scrub_keeps_only_the_source_filename(self):
        export = self.root / "N03_clip_07_an.xml"
        write(Video("clip_07", 1280, 720, 50), export)
        for source in (r"C:\fixture\blurred_part3.mp4", "/fixture/blurred_part3.mp4",
                       "https://example.invalid/videos/blurred_part3.mp4?ref=fixture"):
            with self.subTest(source=source):
                self.set_export_source(export, source)
                self.assertTrue(cvat_video.scrub_export(export))
                self.assertEqual(ET.parse(export).findtext("meta/task/source"), "blurred_part3.mp4")
                self.assertFalse(cvat_video.scrub_export(export))

    def test_export_scrub_preserves_identity_time_and_tracks(self):
        export = self.root / "N03_clip_01_an.xml"
        write(synthetic.gold(), export)
        tree = ET.parse(export)
        task = tree.find("meta/task")
        ET.SubElement(task, "created").text = "2026-12-05T07:30:00Z"
        ET.SubElement(ET.SubElement(task, "owner"), "email").text = "qa@example.invalid"
        ET.SubElement(ET.SubElement(task, "assignee"), "username").text = "qa"
        segments = ET.SubElement(task, "segments")
        ET.SubElement(ET.SubElement(segments, "segment"), "url").text = "https://example.invalid/jobs/2"
        tree.write(export, encoding="utf-8")
        orig = cvat_video.load(export)
        orig_created = session.task_created(export.read_bytes())
        self.assertTrue(cvat_video.scrub_export(export))
        self.assertFalse(cvat_video.scrub_export(export))
        self.assertNotIn("example.invalid", export.read_text(encoding="utf-8"))
        self.assertEqual(cvat_video.load(export), orig)
        self.assertEqual(session.task_created(export.read_bytes()), orig_created)

    def test_submission_rejects_missing_round_gold_and_score_report(self):
        assignment = session.assign("N03", "TEST", session.load_pool("9"))
        submission = self.root / "submission"
        v1 = submission / "cvat_export" / "v1"
        v1.mkdir(parents=True)
        for clip in (assignment["overlap"], *assignment["private"]):
            write(Video(clip, 1280, 720, 50), v1 / f"N03_{clip}_an.xml")
        argv = ["verify", "--submission", "--team", "N03", "--code", "TEST", "--pool", "9", str(submission)]
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            self.assertEqual(session.main(argv), 1)
        self.assertIn("gold_report.md", output.getvalue())
        self.assertIn("team-gold", output.getvalue())
        self.assertIn("v0", output.getvalue())

    def test_qc_resolves_track_frame_and_label_against_export(self):
        path = self.root / "N03_clip_01_team-gold.xml"
        video = synthetic.gold()
        video.name = "clip_01"
        write(video, path)
        sheet = self.root / "qc.csv"
        valid = dict(label_id="L1", clip="clip_01", frame=0, track_id=1, label="lane")
        rows = [valid, valid | dict(label_id="L2", frame=100), valid | dict(label_id="L3", track_id=999),
                valid | dict(label_id="L4", frame=1, label="traffic_light")]
        with sheet.open("w", encoding="utf-8", newline="") as out:
            csv_writer = csv.DictWriter(out, fieldnames=gold_compare.QC_COLUMNS)
            csv_writer.writeheader()
            csv_writer.writerows(rows)
        qc = gold_compare.read_qc(str(sheet), gold_compare.qc_reference_exports(self.root, "N03"))
        self.assertEqual(qc.n_checked, 1)
        self.assertEqual(len(qc.unknown_severity), 3)

    def test_same_clip_uses_source_when_coach_task_name_is_generic(self):
        model, reviewed = self.exports("N03_clip_01_model.xml", "N03_clip_01_review.xml",
                                       "Coach pre-label batch", "clip_01")
        xml = ET.parse(model)
        source = ET.SubElement(xml.find("meta/task"), "source")
        source.text = "clip_01.mp4"
        xml.write(model, encoding="utf-8")
        paths = [model, reviewed]
        cvat_video.require_same_clip(paths, [cvat_video.load(p) for p in paths])
        source.text = "clip_02.mp4"
        xml.write(model, encoding="utf-8")
        with self.assertRaises(CvatFormatError):
            cvat_video.require_same_clip(paths, [cvat_video.load(p) for p in paths])

    def test_submission_flags_wrong_session_and_half_length_export(self):
        pool = session.load_pool("9")
        a = session.assign("N03", "TEST", pool)
        sub = self.root / "submission"
        export = sub / "cvat_export/v1"
        export.mkdir(parents=True)
        (sub / "session.md").write_text(session.assignment_markdown(session.assign("N04", "OTHER", pool)),
                                        encoding="utf-8")
        clip = a["private"][0]
        write(Video(clip, 1280, 720, 25), export / f"N03_{clip}_an.xml")
        md, problems = session.verify_submission(a, sub, None, pool)
        self.assertGreater(problems, 0)
        self.assertIn("session.md không khớp", md)
        self.assertIn("25/50 frame", md)

    def test_gold_report_detects_changed_xml_even_if_scores_are_unchanged(self):
        gold, annotator = map(Path, self.exports("N03_clip_01_team-gold.xml", "N03_clip_01_an.xml", "clip_01", "clip_01"))
        before, *_ = gold_compare.build_report(str(gold), [str(annotator)])
        annotator.write_bytes(annotator.read_bytes() + b"\n<!-- changed export -->\n")
        after, *_ = gold_compare.build_report(str(gold), [str(annotator)])
        self.assertNotEqual(before, after)

    def test_iaa_displays_raw_agreement_as_percent(self):
        files = self.exports("N03_clip_01_an.xml", "N03_clip_01_binh.xml", "clip_01", "clip_01")
        report = iaa_video.to_markdown(iaa_video.analyse(files))
        self.assertIn("100,0%", report)

    def iaa_rounds(self):
        result = {}
        for version in ("v0", "v1"):
            directory = self.root / version
            directory.mkdir()
            result[version] = []
            for task_id, alias in enumerate(("an", "binh"), start=1):
                path = directory / f"N03_clip_01_{alias}.xml"
                video = synthetic.gold()
                video.name = "clip_01"
                write(video, path)
                tree = ET.parse(path)
                ET.SubElement(tree.find("meta/task"), "id").text = str(task_id)
                tree.write(path, encoding="utf-8")
                result[version].append(str(path))
        return result

    def test_iaa_submission_detects_stale_xml_and_duplicate_v0_task(self):
        rounds = self.iaa_rounds()
        md, _ = iaa_video.build_submission_report(rounds)
        second = Path(rounds["v0"][1])
        second.write_bytes(second.read_bytes() + b"\n<!-- new export -->")
        updated, _ = iaa_video.build_submission_report(rounds)
        self.assertNotEqual(md, updated)
        second.write_bytes(Path(rounds["v0"][0]).read_bytes())
        with self.assertRaisesRegex(CvatFormatError, "v0"):
            iaa_video.build_submission_report(rounds)

    def test_iaa_submission_rejects_source_change_between_rounds(self):
        rounds = self.iaa_rounds()
        for version, extension in (("v0", "mp4"), ("v1", "mov")):
            for path in rounds[version]:
                self.set_export_source(path, f"clip_01.{extension}")
        with self.assertRaisesRegex(CvatFormatError, "tên video nguồn khác nhau"):
            iaa_video.build_submission_report(rounds)

    def test_regenerating_iaa_preserves_written_analysis(self):
        rounds = self.iaa_rounds()
        out = self.root / "iaa_report.md"
        argv = [*rounds["v0"], "--v1", *rounds["v1"], "--out", str(out)]
        with redirect_stdout(StringIO()):
            self.assertEqual(iaa_video.main(argv), 0)
            note = "- clip_01 f15: kiểm lại nhóm biển.\n"
            out.write_text(out.read_text(encoding="utf-8") + note, encoding="utf-8")
            self.assertEqual(iaa_video.main(argv), 0)
        self.assertTrue(out.read_text(encoding="utf-8").endswith(note))

    def test_decision_compares_one_final_verdict_from_the_memo(self):
        good = "Quyết định: ↻ Rework — lý do: 4/60 lỗi chính."
        old = "Quyết định: ✓ Release — lý do: mẫu cũ."
        template = "Quyết định: Release / Hold / Rework — lý do: …"
        self.assertEqual(session.memo_verdict(good), "Rework")
        self.assertEqual(session.memo_verdict(old), "Release")
        self.assertIsNone(session.memo_verdict(template))
        self.assertIsNone(session.memo_verdict(f"{good}\n{old}"))

    def test_qc_requires_rule_id_on_error_rows(self):
        rows = [
            dict(label_id="L1", clip="clip_01", frame=0, track_id=1, label="traffic_light",
                 qc_code="QCV-22", severity="chính", rule_id="  "),
            dict(label_id="L2", clip="clip_01", frame=1, track_id=1, label="traffic_light"),
        ]
        qc = self.qc(rows)
        self.assertEqual(qc.n_checked, 1)
        self.assertIn("Rule ID", qc.unknown_severity[0])

    def test_qc_covers_required_clips_without_counting_stretch(self):
        pool = session.load_pool("9")
        assignment = session.assign("N03", "TEST", pool)
        core = [assignment["overlap"], *assignment["private"]]
        empty, stretch = core[-1], assignment["stretch"][0]
        for clip in [*core, stretch]:
            video = Video(clip, 1280, 720, 50) if clip == empty else synthetic.gold()
            video.name = clip
            alias = "team-gold" if clip == core[0] else "an"
            write(video, self.root / f"N03_{clip}_{alias}.xml")
        refs = gold_compare.qc_reference_exports(self.root, "N03",
                                                 gold_compare.qc_clips_from_session(session.assignment_markdown(assignment)))
        self.assertEqual(set(refs), set(core))

        sheet = self.root / "qc.csv"
        def write_sample(rows):
            synthetic.write_qc(sheet, [dict(qc_code="", severity="") | row for row in rows])

        overlap_samples = [dict(label_id=str(i), clip=core[0], frame=i % 50, track_id=1 + i // 50, label="lane")
                           for i in range(60)]
        write_sample(overlap_samples)
        md, _, qc, decision = gold_compare.build_report(None, [], str(sheet), refs)
        self.assertEqual(qc.missing_coverage, core[1:-1])
        self.assertEqual(decision.verdict, "Kiểm thêm")
        self.assertIn(f"| {empty} | 0 | 0 |", md)

        other_samples = [dict(label_id=f"C{i}", clip=clip, frame=0, track_id=1, label="lane")
                         for i, clip in enumerate(core[1:-1])]
        write_sample(overlap_samples + other_samples)
        _, _, qc, decision = gold_compare.build_report(None, [], str(sheet), refs)
        self.assertFalse(qc.missing_coverage)
        self.assertEqual(decision.verdict, "Release")

        write_sample(overlap_samples + other_samples + [
            dict(label_id="extra", clip=stretch, frame=0, track_id=1, label="lane"),
        ])
        _, _, qc, decision = gold_compare.build_report(None, [], str(sheet), refs)
        self.assertEqual(qc.n_checked, 65)
        self.assertIn(stretch, qc.unknown_severity[0])
        self.assertEqual(decision.verdict, "Kiểm thêm")

    def test_short_coach_clip_does_not_overwrite_a_valid_output(self):
        out = self.root / "clip_01.mp4"
        out.write_bytes(b"old clip")
        def ffmpeg(cmd, dry):
            Path(cmd[-1]).write_bytes(b"short clip")
            return 0
        stderr = StringIO()
        with (patch.object(make_clips, "_run", side_effect=ffmpeg),
              patch.object(make_clips.shutil, "which", return_value="ffprobe"),
              patch.object(make_clips.subprocess, "run", return_value=make_clips.subprocess.CompletedProcess(
                  ["ffprobe"], 0, stdout="5\n", stderr="")),
              redirect_stderr(stderr)):
            self.assertEqual(make_clips.main(["cut", "blurred.mp4", "--start", "10", "--out", str(out)]), 2)
        self.assertIn("5/50 frame", stderr.getvalue())
        self.assertEqual(out.read_bytes(), b"old clip")
