"""Synthetic statement PoC, no real bank data. Run from poc/."""
from datetime import date
from decimal import Decimal
from pathlib import Path
import re, json, argparse
import pdfplumber
from pypdf import PdfReader

HEADER='FINIG SYNTHETIC STATEMENT v1'
MAX_BYTES=10*1024*1024
ROW=re.compile(r'^(\d{4}-\d{2}-\d{2})\s+(KZT|USD|EUR)\s+([+-]\d+\.\d{2})\s+(.+)$')
class ImportError(ValueError): pass

def parse(path, engine='pdfplumber'):
    path=Path(path)
    if path.suffix.lower()!='.pdf' or not path.is_file(): raise ImportError('Expected PDF file')
    if path.stat().st_size>MAX_BYTES: raise ImportError('File exceeds limit')
    with path.open('rb') as f:
        if f.read(5)!=b'%PDF-': raise ImportError('Invalid PDF signature')
    try:
        if engine=='pdfplumber':
            with pdfplumber.open(path) as pdf:
                if len(pdf.pages)>20: raise ImportError('Page limit exceeded')
                pages=[p.extract_text() or '' for p in pdf.pages]
        elif engine=='pypdf':
            pdf=PdfReader(path)
            if pdf.is_encrypted: raise ImportError('Encrypted PDF')
            if len(pdf.pages)>20: raise ImportError('Page limit exceeded')
            pages=[p.extract_text() or '' for p in pdf.pages]
        else: raise ImportError('Unknown engine')
    except ImportError: raise
    except Exception as exc: raise ImportError('Unreadable or encrypted PDF') from exc
    rows=[]
    for page_no, page in enumerate(pages,1):
        lines=[line.strip() for line in page.splitlines() if line.strip()]
        if not lines or lines[0]!=HEADER: raise ImportError('Unsupported layout or no text layer')
        for line_no,line in enumerate(lines[1:],2):
            if line=='DATE CURRENCY AMOUNT DESCRIPTION': continue
            if line.startswith('END OF STATEMENT'): continue
            m=ROW.fullmatch(line)
            if not m: raise ImportError('Invalid transaction row; entire batch rejected')
            ds,cur,amount,description=m.groups()
            try: date.fromisoformat(ds)
            except ValueError as exc: raise ImportError('Invalid date') from exc
            val=Decimal(amount)
            if val==0: raise ImportError('Zero amount')
            rows.append(dict(date=ds,currency=cur,direction='in' if val>0 else 'out',
                             amount=str(abs(val)),description=description,source='PDF',page=page_no,row=line_no))
            if len(rows)>1000: raise ImportError('Row limit exceeded')
    if not rows: raise ImportError('No transactions')
    return rows

def summarize(rows):
    result={}
    for r in rows:
        cur=r['currency']
        totals=result.setdefault(cur,{'incoming':Decimal('0.00'),'outgoing':Decimal('0.00')})
        totals['incoming' if r['direction']=='in' else 'outgoing']+=Decimal(r['amount'])
    return {cur:{k:str(v) for k,v in t.items()} for cur,t in result.items()}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('pdf'); ap.add_argument('--engine',choices=['pdfplumber','pypdf'],default='pdfplumber')
    a=ap.parse_args()
    try:
        rows=parse(a.pdf,a.engine)
        print(json.dumps({'records':rows,'totals':summarize(rows)},indent=2))
    except ImportError as e: ap.exit(2,'Import rejected: '+str(e)+'\n')

if __name__=='__main__': main()
