import copy
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/distill.py"
EXAMPLE=ROOT/"examples/intermediate-loss.json"
spec=importlib.util.spec_from_file_location("distill",SCRIPT)
mod=importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

class Tests(unittest.TestCase):
    def setUp(self):
        self.card=json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_fixture_and_expected_structure(self):
        self.assertEqual(mod.validate(self.card),[])
        note=mod.render(self.card)
        self.assertIn("## Evidence",note)
        self.assertIn("## Does not apply when / limits",note)
        self.assertIn("synthetic-test",note)
        self.assertIn("not prove a live route",note)

    def test_evidence_and_limits_required(self):
        for field in ("evidence","applies_when","does_not_apply_when"):
            card=copy.deepcopy(self.card)
            card[field]=[]
            self.assertTrue(mod.validate(card))

    def test_candidate_disallowed_for_export(self):
        self.card["status"]="candidate"
        self.assertEqual(mod.validate(self.card),[])
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                mod.export(self.card,Path(tmp),True)
            self.assertEqual(list(Path(tmp).iterdir()),[])

    def test_explicit_approval_required_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            with self.assertRaises(ValueError):
                mod.export(self.card,folder,False)
            name=mod.export(self.card,folder,True)
            prior=(folder/name).read_bytes()
            self.card["title"]="Changed title"
            with self.assertRaises(FileExistsError):
                mod.export(self.card,folder,True)
            self.assertEqual((folder/name).read_bytes(),prior)

    def test_search_only_generated_notes(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            mod.export(self.card,folder,True)
            (folder/"unrelated.md").write_text("intermediate loss",encoding="utf-8")
            self.assertEqual(mod.find(folder,"INTERMEDIATE loss"),["mtr-intermediate-loss.md"])
            self.assertEqual(mod.find(folder,"database"),[])

    def test_privacy_tripwires(self):
        for bad in ("token=abc123", "user@example.com", "192.0.2.8",
                    "2001:db8::1", "https://example.test/private", "/home/example/private",
                    "C:\\Users\\example", "sk-abcdefgh1234567890"):
            card=copy.deepcopy(self.card)
            card["observation"]=bad
            errors=mod.validate(card)
            self.assertTrue(errors,bad)
            self.assertNotIn(bad,str(errors))

    def test_reject_non_slug_invalid_types_and_extra_fields(self):
        for field,value in (("id","../../escape"),("id","con"),("schema_version",True),("status",[]),
                            ("tags",["network","network"]),("evidence",[{"kind":[]}]),
                            ("title",None),("title","bad\n# heading")):
            card=copy.deepcopy(self.card)
            card[field]=value
            self.assertTrue(mod.validate(card),field)
        self.card["extra"]="untrusted"
        self.assertTrue(mod.validate(self.card))

    def test_duplicate_json_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"bad.json"
            p.write_text('{"id":"one","id":"two"}',encoding="utf-8")
            with self.assertRaises(ValueError):
                mod.read_json(p)

    def test_markdown_treated_as_text(self):
        self.card["lesson"]="<script>alert(1)</script> [click](relative)"
        self.assertEqual(mod.validate(self.card),[])
        note=mod.render(self.card)
        self.assertNotIn("<script>",note)
        self.assertIn("&lt;script&gt;",note)
        self.assertNotIn("[click](relative)",note)

    def test_cli_full_workflow(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(*args):
                return subprocess.run([sys.executable,str(SCRIPT),*map(str,args)],capture_output=True,text=True,encoding="utf-8")
            self.assertEqual(run("check",EXAMPLE).returncode,0)
            self.assertIn("Reusable lesson",run("preview",EXAMPLE).stdout)
            self.assertEqual(run("export",EXAMPLE,"--directory",tmp).returncode,2)
            self.assertEqual(run("export",EXAMPLE,"--directory",tmp,"--approved").returncode,0)
            self.assertEqual(run("export",EXAMPLE,"--directory",tmp,"--approved").returncode,2)
            self.assertEqual(json.loads(run("find","--directory",tmp,"loss").stdout),["mtr-intermediate-loss.md"])

if __name__=="__main__":
    unittest.main()
