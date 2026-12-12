from io import StringIO
import unittest

from job import run


class BatchContract(unittest.TestCase):
    def test_same_input_produces_the_same_output(self):
        source = '{"name":" Example "}\n\n{"name":"Second"}\n'
        first, replay = StringIO(), StringIO()
        run(StringIO(source), first)
        run(StringIO(source), replay)
        self.assertEqual(first.getvalue(), replay.getvalue())
        self.assertEqual(first.getvalue(), '{"name": "Example"}\n{"name": "Second"}\n')
