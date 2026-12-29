"""Use the archived T4 development run. Tampering tests never enter reported metrics."""
import json, tempfile, unittest
from pathlib import Path
from .gpu_score import original

class ExportChecks(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)
        self.rows=list(map(json.loads, Path("data/gpu-dev/dev-open.jsonl").read_text(encoding="utf8").splitlines()))

    def score(self):
        (self.path/"gpu-dev.jsonl").write_text("".join(json.dumps(r)+"\n" for r in self.rows))
        return original(self.path,"gpu-dev")["decide"]

    def test_real_export(self):
        m=self.score()
        self.assertEqual((m["correct"],m["accepted"],m["review"]),(13,13,12))

    def test_truncation(self):
        self.rows.pop()
        self.assertRaises(ValueError,self.score)

    def test_order(self):
        self.rows.reverse()
        self.assertRaises(ValueError,self.score)

    def test_prompt(self):
        self.rows[0]["prompt_hash"]=""
        self.assertRaises(ValueError,self.score)

    def test_crop(self):
        next(r for r in self.rows if "second_reading" in r).pop("second_reading")
        self.assertRaises(ValueError,self.score)

    def test_changed_decision(self):
        self.rows[0]["start"]=not self.rows[0]["start"]
        self.assertRaises(ValueError,self.score)
