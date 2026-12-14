import unittest

if __package__:
    from . import drought
else:
    import drought


class DroughtTest(unittest.TestCase):
    def test_complete_record(self):
        table = drought.annual(drought.verify())
        self.assertEqual(len(table), 24)
        self.assertEqual(table[-2][5:7], ['92.5495', 2])
        self.assertEqual(table[-1][1], '41.2381')
        for row in table[1:]:
            groups = list(map(float, row[1:5]))
            self.assertEqual(groups, sorted(groups, reverse=True))

    def test_bad_coverage(self):
        rows = drought.verify()
        for invalid in [rows[:-1],rows+[rows[-1]], [dict(rows[0], d0='-1'), *rows[1:]]]:
            with self.assertRaises(ValueError):
                drought.annual(invalid)

    def test_abnormally_dry_excluded(self):
        first = {name: '0' for name in drought.FIELDS}
        first.update(d0='70',d1='30')
        rows = [dict(row,**first) for row in drought.verify()]
        self.assertEqual(drought.annual(rows)[1][1:3],['30.0000','0.0000'])
