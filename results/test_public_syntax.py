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


class FaceSelection(unittest.TestCase):
    stock = '  solid0 = extrude(plan, 6)\n'

    def test_point_and_side_offsets(self):
        from face_picks import picks
        for selector, mask in [('solid0', ''), ('solid0.side(loop.seg[1])', ', within: zone')]:
            code = f'  solid1 = offset({selector}.near([1,2,3]), by: 1{mask})'
            self.assertEqual(list(picks(self.stock + code)),
                             [('solid0', 'extrude', 'offset', 1, bool(mask))])

    def test_reject_unbound_or_mismatched_pick(self):
        from face_picks import picks
        for expr in ['solid1.near([1,2,3]), by: 1', 'near([1,2,3]), by: 1',
                     'solid0.near([1,2,3]), by: 1, within: zone',
                     'solid0.side(loop.seg[1]).near([1,2,3]), by: 1']:
            with self.assertRaises(ValueError):
                list(picks(self.stock + f'  solid1 = offset({expr})'))

    def test_edge_pick_is_not_a_face(self):
        from face_picks import picks
        code = '  solid1 = fillet(edges(near: [1,2,3]), 1)'
        self.assertEqual(list(picks(self.stock + code)), [])
