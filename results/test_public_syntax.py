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

    def test_point_offsets_and_original_cap(self):
        from face_picks import picks
        code = '  solid1 = offset(solid0.near([1,2,3]) + solid0.near([3,2,1]), by: 1)'
        self.assertEqual(list(picks(self.stock + code)),
                         [('solid0', 'extrude', 'offset', 1, False)] * 2)
        for finish in ['fillet', 'chamfer']:
            stock = self.stock + f'  solid1 = {finish}(edges(near: [1,2,0]), 1)\n'
            code = '  solid2 = shell(open: solid0.near([1,2,6]), wall: 1)'
            self.assertEqual(list(picks(stock + code)),
                             [('solid0', 'extrude', 'shell', 2, False)])
            with self.assertRaisesRegex(ValueError, 'cap picked through finish'):
                list(picks(stock + code.replace('solid0', 'solid1')))

    def test_masked_whole_face_fails_even_with_side_qualifier(self):
        from face_picks import picks
        for selector in ['solid0.side(loop.seg[1]).near([1,2,3])',
                         'solid0.side(loop.seg[1])', 'solid0.near([1,2,3])']:
            with self.assertRaisesRegex(ValueError, 'Masked whole-face'):
                list(picks(self.stock + f'  solid1 = offset({selector}, by: -1, within: plan)'))

    def test_mask_on_continuation_line_fails(self):
        from face_picks import picks
        code = '  solid1 = offset(solid0.near([1,2,3]), by: -1,\n    within: plan)'
        with self.assertRaisesRegex(ValueError, 'Masked whole-face'):
            list(picks(self.stock + code))

    def test_reject_unbound_or_mismatched_pick(self):
        from face_picks import picks
        for expr in ['solid1.near([1,2,3]), by: 1', 'near([1,2,3]), by: 1',
                     'solid0.near([1,2,3]), by: 1, within: zone',
                     'solid0.side(loop.seg[1]).near([1,2,3]), by: 1']:
            with self.assertRaises(ValueError):
                list(picks(self.stock + f'  solid1 = offset({expr})'))

    def test_marks_require_exact_selection_and_verdict(self):
        from face_picks import check_marks
        case = dict(id='a', outcome='pass', result='1e-7')
        expected = {'a': ('pass', '1e-7')}
        check_marks([case], expected)
        for cases in [[], [case, case], [dict(case, id='b')],
                      [dict(case, outcome='fail')], [dict(case, result='refusal')]]:
            with self.assertRaises(ValueError):
                check_marks(cases, expected)

    def test_edge_pick_is_not_a_face(self):
        from face_picks import picks
        code = '  solid1 = fillet(edges(near: [1,2,3]), 1)'
        self.assertEqual(list(picks(self.stock + code)), [])
