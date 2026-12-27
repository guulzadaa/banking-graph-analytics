import {validAmount,validEmail,validatePdf} from './validation';
describe('FinIG form validation',()=>{
 it('accepts positive decimal amounts',()=>{expect(validAmount('100.25')).toBeTrue();expect(validAmount('1')).toBeTrue();});
 it('rejects zero, negatives and excessive precision',()=>{for(const x of ['0','-1','1.234','abc',''])expect(validAmount(x)).toBeFalse();});
 it('validates email',()=>{expect(validEmail('demo@example.test')).toBeTrue();expect(validEmail('invalid')).toBeFalse();});
 it('rejects non-PDF, empty and oversized files',()=>{expect(validatePdf({name:'x.txt',size:100})).not.toBe('');expect(validatePdf({name:'x.pdf',size:0})).not.toBe('');expect(validatePdf({name:'x.pdf',size:10485761})).not.toBe('');});
 it('accepts a valid PDF selection',()=>expect(validatePdf({name:'test.PDF',size:1024})).toBe(''));
});
