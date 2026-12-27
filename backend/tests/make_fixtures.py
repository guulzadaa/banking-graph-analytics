from pathlib import Path
from reportlab.pdfgen import canvas
from pypdf import PdfReader,PdfWriter
import json
BASE=Path(__file__).parent/'fixtures'
VALID=[
'2026-12-20 KZT +10000.00 Salary',
'2026-12-20 KZT -2500.50 Grocery',
'2026-12-21 KZT -999.50 Transport',
'2026-12-22 USD +20.00 Refund',
'2026-12-23 USD -5.25 Cafe',
]
def create(name,rows,header='FINIG SYNTHETIC STATEMENT v1',multipage=False):
    BASE.mkdir(exist_ok=True)
    c=canvas.Canvas(str(BASE/name),pagesize=(595,842), invariant=1)
    def page(lines):
        t=c.beginText(40,790);t.setFont('Helvetica',12)
        for line in [header,'DATE CURRENCY AMOUNT DESCRIPTION']+lines+['END OF STATEMENT']: t.textLine(line)
        c.drawText(t);c.showPage()
    if multipage:
        page(rows[:2]); page(rows[2:])
    else: page(rows)
    c.save()
def generate():
    create('valid.pdf',VALID)
    create('multipage.pdf',VALID,multipage=True)
    create('invalid_date.pdf',['2026-02-30 KZT +1.00 Error'])
    create('unsupported_currency.pdf',['2026-12-20 ABC +1.00 Error'])
    create('zero.pdf',['2026-12-20 KZT +0.00 Error'])
    create('malformed.pdf',[VALID[0],'missing fields'])
    create('unsupported.pdf',VALID,header='OTHER STATEMENT')
    c=canvas.Canvas(str(BASE/'empty.pdf'),invariant=1);c.showPage();c.save()
    w=PdfWriter();w.append(PdfReader(BASE/'valid.pdf'));w.encrypt('synthetic-test')
    with (BASE/'encrypted.pdf').open('wb') as f:w.write(f)
    (BASE/'bad.pdf').write_bytes(b'not a pdf')
    (BASE/'not_pdf.txt').write_text('not a PDF')
    expected=[]
    for i,line in enumerate(VALID,3):
        ds,cur,amt,desc=line.split(' ',3)
        expected.append(dict(date=ds,currency=cur,direction='in' if amt[0]=='+' else 'out',amount=amt[1:],description=desc,source='PDF',page=1,row=i))
    (BASE/'expected.json').write_text(json.dumps(expected,indent=2))
if __name__=='__main__': generate()
