export function validAmount(value:string):boolean{return /^(?:\d{1,16})(?:\.\d{1,2})?$/.test(value)&&Number(value)>0;}
export function validatePdf(file:Pick<File,'name'|'size'>):string {if(!file.name.toLowerCase().endsWith('.pdf'))return 'Choose a PDF file.';if(file.size===0)return 'File is empty.';if(file.size>10*1024*1024)return 'PDF exceeds 10 MB.';return '';}
export function validEmail(value:string){return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value.trim());}
