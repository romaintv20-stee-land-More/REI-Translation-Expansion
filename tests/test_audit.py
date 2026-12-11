import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from audit import audit,load_strings,placeholders

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.upstream={"en_us":{"key.a":"Hello %s","key.b":"§cWarning {count}","key.c":"Yes"},"fr_fr":{"key.c":"Oui"}}

    def test_valid_missing_only(self):
        r=audit(self.upstream,["fr_fr"],{"fr_fr":{"key.a":"Bonjour %s","key.b":"§cAvertissement {count}"}})
        self.assertEqual(r["issues"],[])
        self.assertEqual(r["valid_additions"],2)
        self.assertEqual(next(x for x in r["locales"] if x["locale"]=="fr_fr")["missing_after"],0)

    def test_existing_official_rejected(self):
        r=audit(self.upstream,["fr_fr"],{"fr_fr":{"key.c":"Ouais"}})
        self.assertEqual(len(r["issues"]),1)
        self.assertEqual(r["valid_additions"],0)

    def test_missing_placeholder_and_color_rejected(self):
        r=audit(self.upstream,["fr_fr"],{"fr_fr":{"key.a":"Bonjour","key.b":"Avertissement {count}"}})
        self.assertEqual(len(r["issues"]),2)

    def test_unknown_key_rejected(self):
        r=audit(self.upstream,["fr_fr"],{"fr_fr":{"other":"Texte"}})
        self.assertEqual(len(r["issues"]),1)

    def test_empty_translation_rejected(self):
        r=audit(self.upstream,["fr_fr"],{"fr_fr":{"key.a":""}})
        self.assertEqual(len(r["issues"]),1)

    def test_duplicate_keys_rejected(self):
        with self.assertRaises(ValueError):
            load_strings('{"key":"a","key":"b"}')

    def test_nonstring_rejected(self):
        with self.assertRaises(ValueError):
            load_strings('{"key":42}')

    def test_tokens_count(self):
        self.assertEqual(placeholders("%s %s §a{count}")["%s"],2)

if __name__=="__main__":
    unittest.main()
