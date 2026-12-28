import unittest
from copy import deepcopy

from public_syntax import has_endpoint_fillet, release_selection


class ReleaseSelection(unittest.TestCase):
    def test_fresh_translation_keeps_controls_and_other_blocks(self):
        rows = {str(i): dict(family=str(i), sample='1', outcome='pass', blocked='')
                for i in range(200)}
        controls = set(rows)
        rows['failure'] = dict(family='other', sample='0', outcome='fail', blocked='')
        for family in ('closed', 'fillet-variable-dies-out-where-its-faces-touch'):
            rows[family] = dict(family=family, sample='0', outcome='unsupported',
                                blocked='fillet_variable', request='fillet_variable')
        previous = deepcopy(rows)
        sample, selected = release_selection(rows)
        self.assertEqual(rows, previous)
        self.assertEqual(sample, controls)
        self.assertEqual(selected - sample, {'failure', 'fillet-variable-dies-out-where-its-faces-touch'})

    def test_stock_and_constant_fillet_are_insufficient(self):
        stock = 'part "Example" {\n  solid1 = cut(import: "b.part", outside: true)\n'
        pick = '  solid2 = fillet(edges(near: [1, 2, 3]), '
        law = '[1, 2], at: [[0, 0, 0], [4, 0, 0]])\n'
        self.assertFalse(has_endpoint_fillet(stock + '}'))
        self.assertFalse(has_endpoint_fillet(stock + pick + '1)\n}'))
        self.assertTrue(has_endpoint_fillet(stock + pick + law + '}\n'))
