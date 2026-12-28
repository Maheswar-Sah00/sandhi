"""Interface checks only. Does not create or score datasets."""
import inspect
import unittest
from unittest.mock import patch
from eval import project, predict, VARIANTS
from engine import decide, release
from reader import parse
from reader.__main__ import pages
from pathlib import Path
from tempfile import TemporaryDirectory
import json


class Isolation(unittest.TestCase):
    def test_reader_rejects_extra_columns_before_image_loading(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"probe.jsonl"
            path.write_text(json.dumps(dict(page_id="a",position=1,sha256="",bundle_id="b",image="x",start=True)))
            with self.assertRaisesRegex(ValueError,"manifest"):
                next(pages(path))

    def test_no_label_channel(self):
        probe=dict(start=None,fields={},page_id="original",label=True,ocr="New",condition="flag",
                   image="path",truth=True,bundle_id="sample",position=3,expected=True)
        row=project(probe,0)
        self.assertFalse(set(row).intersection({"label","truth","ocr","condition","position","bundle_id","image","expected"}))
        self.assertEqual(row["page_id"],"0")
        with patch("builtins.open",side_effect=AssertionError("decision I/O")),patch.object(Path,"open",side_effect=AssertionError("decision I/O")):
            d=predict({"a":probe,"b":probe},{"test":["a","b"]},decide)
        self.assertEqual(d["full"]["b"]["boundary"]["status"],"abstain")
        self.assertFalse(release(list(d["full"].values())))

    def test_bad_json_never_creates_evidence(self):
        for malformed in ("", "{}", "invalid JSON", "null"):
            row=parse(malformed)
            self.assertIsNone(row["start"])
            self.assertFalse(any(row["fields"].values()))

    def test_ids_not_content(self):
        for v in VARIANTS:
            def results(pid):
                return [(r["boundary"],r["fields"]) for r in decide([dict(page_id=pid),dict(page_id=pid+"2")],variant=v)]
            self.assertEqual(results("new"),results("continue"))
