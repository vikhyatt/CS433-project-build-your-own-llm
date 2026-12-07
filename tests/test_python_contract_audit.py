import unittest
from scripts.python_contract_audit import inspect_contract

class ContractAuditTests(unittest.TestCase):
    def test_unknown_is_not_rejected(self):
        r=inspect_contract('Return a result','def f(x):\n return 3')
        self.assertEqual(r['signature_status'],'unknown')
        self.assertEqual(r['functions'][0]['unused_arguments'],['x'])
        self.assertNotIn('reject',r)

    def test_nested_function_does_not_supply_outer_return(self):
        r=inspect_contract('','def outer(x):\n def inner():\n  return x\n')
        outer=r['functions'][0]
        self.assertEqual(outer['returns'],[])
        self.assertEqual(outer['used_arguments'],[])

    def test_signatures_and_mutations(self):
        r=inspect_contract('Implement def f(x, *, n):','def f(x, *, n):\n x.sort()\n x[0]=n\n return x')
        self.assertEqual(r['signature_status'],'match')
        self.assertEqual(len(r['functions'][0]['mutation_observations']),2)
        self.assertEqual(r['functions'][0]['mutation_contract_status'],'unknown')
        self.assertIn('ordering',r['operations']);self.assertIn('indexing',r['operations'])
        self.assertEqual(inspect_contract('def f(x):','def other(x):\n return x')['signature_status'],'mismatch')

    def test_operation_taxonomy_and_dependencies(self):
        r=inspect_contract('','from collections import Counter\ndef f(x):\n return sum(int(i) for i in sorted(x) if i)')
        self.assertTrue({'ordering','aggregation','filtering','type_conversion'}<=set(r['operations']))
        self.assertEqual(r['dependencies'],[dict(module='collections',stdlib=True)])

if __name__=='__main__':unittest.main()
