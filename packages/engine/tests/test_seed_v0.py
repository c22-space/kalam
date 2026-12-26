import copy
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from kalam_seed import compute_version, validate  # noqa: E402

import utils.transport
import utils.session
FIX = pathlib.Path(__file__).parent / "fixtures"


def load(name):
    return json.loads((FIX / name).read_text(encoding="utf-8"))


def sealed(doc):
    doc = copy.deepcopy(doc)
    doc["version"] = compute_version(doc)
    return doc


class SeedV0(unittest.TestCase):
    def setUp(self):
        self.good = load("valid_prd.json")

    def test_good_fixture_is_valid(self):
        self.assertEqual(validate(self.good), [])

    def test_version_is_canonical_hash(self):
        self.assertEqual(self.good["version"], compute_version(self.good))

    def test_key_order_and_whitespace_do_not_change_version(self):
        reordered = dict(reversed(list(self.good.items())))
        self.assertEqual(compute_version(reordered), compute_version(self.good))

    def test_content_change_changes_version(self):
        changed = copy.deepcopy(self.good)
        changed["fields"]["goals"]["value"] += " plus one"
        self.assertNotEqual(compute_version(changed), compute_version(self.good))

    def test_wrong_schema_rejected(self):
        d = copy.deepcopy(self.good); d["schema"] = "kalam/1"
        self.assertTrue(any("schema" in e for e in validate(d)))

    def test_bad_id_rejected(self):
        d = copy.deepcopy(self.good); d["id"] = "prd-1"
        self.assertTrue(any("id must match" in e for e in validate(d)))

    def test_unknown_ontology_rejected(self):
        d = sealed({**self.good, "ontology": "screenplay"})
        self.assertTrue(any("ontology" in e for e in validate(d)))

    def test_provided_without_value_rejected(self):
        d = copy.deepcopy(self.good); d["fields"]["problem"] = {"state": "provided"}
        self.assertTrue(any("no non-empty value" in e for e in validate(d)))

    def test_missing_with_value_rejected(self):
        d = copy.deepcopy(self.good); d["fields"]["problem"] = {"state": "missing", "value": "x"}
        self.assertTrue(any("must not carry a value" in e for e in validate(d)))

    def test_invalid_state_rejected(self):
        d = copy.deepcopy(self.good); d["fields"]["problem"] = {"state": "maybe"}
        self.assertTrue(any("invalid state" in e for e in validate(d)))

    def test_absent_required_field_rejected(self):
        d = copy.deepcopy(self.good); del d["fields"]["non_goals"]
        self.assertTrue(any("'non_goals' is required" in e for e in validate(d)))

    def test_missing_state_is_allowed(self):
        d = copy.deepcopy(self.good); d["fields"]["success_metrics"] = {"state": "missing"}
        self.assertEqual(validate(sealed(d)), [])

    def test_stale_version_rejected(self):
        d = copy.deepcopy(self.good); d["title"] = "changed"
        self.assertTrue(any("does not match" in e for e in validate(d)))

    def test_bad_parent_rejected(self):
        d = copy.deepcopy(self.good); d["parent"] = "not-a-hash"
        self.assertTrue(any("parent" in e for e in validate(d)))


if __name__ == "__main__":
    unittest.main()
