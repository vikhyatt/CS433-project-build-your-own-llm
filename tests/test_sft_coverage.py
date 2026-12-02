import unittest
from scripts.audit_sft_coverage import code_properties


class CoverageTests(unittest.TestCase):
    def test_inspects_code_without_executing_it(self):
        result=code_properties('```python\nimport os\ndef f(x):\n    return x+1\n```')
        self.assertTrue(result['parseable'])
        self.assertEqual(result['imports'],['os'])
        self.assertEqual(result['functions'],1)

    def test_rejects_incomplete_python_as_syntax_proxy(self):
        self.assertFalse(code_properties('```python\ndef f(:\n```')['parseable'])

    def test_literal_template_is_only_literal_normalization(self):
        a=code_properties('def f():\n return 3')
        b=code_properties('def f():\n return 8')
        self.assertEqual(a['template_sha256'],b['template_sha256'])
        self.assertNotEqual(a['template_sha256'],code_properties('def g():\n return 3')['template_sha256'])


if __name__=='__main__':unittest.main()
