import {TestBed} from '@angular/core/testing';
import {provideHttpClient} from '@angular/common/http';
import {provideHttpClientTesting,HttpTestingController} from '@angular/common/http/testing';
import {ApiService,Account,Tx} from './api.service';
describe('FinIG API integration adapter',()=>{
 let api:ApiService;let http:HttpTestingController;
 beforeEach(()=>{TestBed.configureTestingModule({providers:[provideHttpClient(),provideHttpClientTesting()]});api=TestBed.inject(ApiService);http=TestBed.inject(HttpTestingController);api.setToken('test-token');});
 afterEach(()=>{http.verify();api.setToken('');});
 it('creates accounts with authorization',()=>{api.post<Account>('accounts',{name:'Cash',type:'cash',currency:'KZT'}).subscribe();const r=http.expectOne('/api/accounts');expect(r.request.method).toBe('POST');expect(r.request.headers.get('Authorization')).toBe('Bearer test-token');r.flush({id:1});});
 it('combines filters and omits empty values',()=>{api.get<Tx[]>('transactions',{q:'food',currency:'KZT',account_id:1,direction:'out',category:''}).subscribe();const r=http.expectOne(x=>x.url==='/api/transactions');expect(r.request.params.get('q')).toBe('food');expect(r.request.params.get('currency')).toBe('KZT');expect(r.request.params.get('account_id')).toBe('1');expect(r.request.params.has('category')).toBeFalse();r.flush([]);});
 it('sends edit and delete requests',()=>{api.patch('transactions/1',{amount:'20'}).subscribe();const p=http.expectOne('/api/transactions/1');expect(p.request.method).toBe('PATCH');p.flush({});api.remove('transactions/1').subscribe();const d=http.expectOne('/api/transactions/1');expect(d.request.method).toBe('DELETE');d.flush({ok:true});});
 it('sends login and clears token',()=>{api.post('auth/login',{email:'demo@example.test',password:'Example123!'}).subscribe();http.expectOne('/api/auth/login').flush({token:'test'});api.setToken('');expect(api.token).toBe('');});
 it('sends multipart PDF data',()=>{api.preview(new File(['test'],'test.pdf')).subscribe();const r=http.expectOne('/api/imports/preview');expect(r.request.body instanceof FormData).toBeTrue();r.flush({records:[]});});
});
