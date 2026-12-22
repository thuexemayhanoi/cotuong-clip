import json
import unittest

from engine import legal
from klib.opening_short.prepare import SRC, SHORT, compile_plan


class MatrixShortPlanTest(unittest.TestCase):
    def setUp(self):
        self.pilots = json.loads(SRC.read_text())
        self.plans = json.loads(SHORT.read_text())

    def test_no_pilot_repeat_and_validate_all_plans(self):
        excluded = {p['matrix'] for p in self.pilots}
        self.assertEqual(excluded, {'CT002','CT007','CT011'})
        ids = [p['id'] for p in self.plans]
        self.assertEqual(len(ids),len(set(ids)))
        self.assertEqual(len(ids),len(set(p['title'] for p in self.plans)))
        for p in self.plans:
            self.assertEqual(p['matrix'],p['id'])
            self.assertNotIn(p['matrix'],excluded)
            self.assertGreaterEqual(len([c for c in compile_plan(p)['scenes'] if c['move']]),2)

    def test_pawn_comparison_checks_king_escapes(self):
        p = compile_plan(next(p for p in self.plans if p['id']=='CT003'))
        straight, across = (c for c in p['scenes'] if c['move'])
        self.assertTrue(straight['check'])
        self.assertFalse(across['check'])
        self.assertEqual(set(legal(straight['after'])),{'e9d9','e9f9'})
        self.assertEqual(set(legal(across['after'])),{'e9d9','e9f9'})

    def test_wrong_duration_and_false_check_rejected(self):
        p = self.plans[0]
        with self.assertRaises(ValueError):
            compile_plan(dict(p,duration=170))
        altered = json.loads(json.dumps(p))
        altered['scenes'][2][4] = False
        with self.assertRaises(ValueError):
            compile_plan(altered)
