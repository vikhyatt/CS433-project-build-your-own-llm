import unittest
from scripts.compare_pretraining_curves import parse

class CurveTests(unittest.TestCase):
    def test_native_log_and_incomplete_trailing_write(self):
        text='Step 00000 | Validation bpb: 4.2\nstep 00000/05176 (0%) | loss: 10.3 | dt: 3ms\nstep 00001/05176 (0%) | loss: 9.2 | dt: 3ms\nstep 00002/05176 (0%) | loss: '
        d=parse(text)
        self.assertEqual(d['training'],[dict(step=0,value=10.3),dict(step=1,value=9.2)])
        self.assertEqual(d['validation'],[dict(step=0,value=4.2)])

    def test_bad_updates_are_not_dropped(self):
        for value in ['nan','inf','1e999']:
            with self.assertRaises(ValueError):parse('Step 00000 | Validation bpb: 4.2\nstep 00000/05176 (0%) | loss: '+value+' | dt: 3ms\n')
        with self.assertRaises(ValueError):parse('Step 00000 | Validation bpb: 4.2\nstep 00000/05176 (0%) | loss: 1.2 | dt: 3ms\nstep 00002/05176 (0%) | loss: 1.1 | dt: 3ms\n')

if __name__=='__main__':unittest.main()
