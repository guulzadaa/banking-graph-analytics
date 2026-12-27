import unittest, json
from pathlib import Path
from app.statement_parser import parse,summarize,ImportError
from tests.make_fixtures import generate, BASE
class ParserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        generate()
        cls.expected=json.loads((BASE/'expected.json').read_text())
    def check_error(self,name):
        for engine in ('pdfplumber','pypdf'):
            with self.subTest(engine=engine):
                with self.assertRaises(ImportError): parse(BASE/name,engine)
    def test_pdfplumber_matches_all_fields(self): self.assertEqual(parse(BASE/'valid.pdf'),self.expected)
    def test_pypdf_matches_all_fields(self): self.assertEqual(parse(BASE/'valid.pdf','pypdf'),self.expected)
    def test_exact_currency_totals(self):
        self.assertEqual(summarize(parse(BASE/'valid.pdf')),{'KZT':{'incoming':'10000.00','outgoing':'3500.00'},'USD':{'incoming':'20.00','outgoing':'5.25'}})
    def test_multipage_sources(self):
        for engine in ('pdfplumber','pypdf'):
            rows=parse(BASE/'multipage.pdf',engine);self.assertEqual(len(rows),5);self.assertEqual([r['page'] for r in rows],[1,1,2,2,2])
    def test_bad_date(self): self.check_error('invalid_date.pdf')
    def test_unsupported_currency(self): self.check_error('unsupported_currency.pdf')
    def test_zero_amount(self): self.check_error('zero.pdf')
    def test_batch_rejection(self): self.check_error('malformed.pdf')
    def test_unknown_layout(self): self.check_error('unsupported.pdf')
    def test_missing_text(self): self.check_error('empty.pdf')
    def test_encrypted(self): self.check_error('encrypted.pdf')
    def test_invalid_signature(self): self.check_error('bad.pdf')
    def test_non_pdf(self): self.check_error('not_pdf.txt')
if __name__=='__main__': unittest.main()

