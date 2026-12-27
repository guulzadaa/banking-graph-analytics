import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
export type Currency='KZT'|'USD'|'EUR';
export interface Account {id:number;name:string;type:'bank'|'cash';currency:Currency}
export interface TxInput {account_id:number;date:string;description:string;category:string;direction:'in'|'out';amount:string}
export interface Tx extends TxInput {id:number;account:string;currency:Currency;source:string}
export interface User {id:number;name:string;email:string}
export interface Auth {token:string;user:User}
export interface Dashboard {currency:Currency;income:string;expenses:string;net:string;count:number;categories:{name:string;amount:string}[];recent:Tx[]}
export interface Preview {layout:string;records:{date:string;description:string;amount:string;direction:string;currency:string;page:number;row:number}[];totals:Record<string,{incoming:string;outgoing:string}>;persisted:boolean}
@Injectable({providedIn:'root'})
export class ApiService {
 constructor(private http:HttpClient){}
 get token(){return sessionStorage.getItem('finig-session')||'';}
 setToken(token:string){if(token)sessionStorage.setItem('finig-session',token);else sessionStorage.removeItem('finig-session');}
 private headers(){return new HttpHeaders({Authorization:'Bearer '+this.token});}
 private params(values:Record<string,string|number>){let p=new HttpParams();for(const [k,v] of Object.entries(values))if(v!==''&&v!==0)p=p.set(k,String(v));return p;}
 get<T>(path:string,values:Record<string,string|number>={}):Observable<T>{return this.http.get<T>('/api/'+path,{headers:this.headers(),params:this.params(values)});}
 post<T>(path:string,body:unknown):Observable<T>{return this.http.post<T>('/api/'+path,body,{headers:this.headers()});}
 patch<T>(path:string,body:unknown):Observable<T>{return this.http.patch<T>('/api/'+path,body,{headers:this.headers()});}
 remove<T>(path:string){return this.http.delete<T>('/api/'+path,{headers:this.headers()});}
 preview(file:File){const form=new FormData();form.append('file',file);return this.post<Preview>('imports/preview',form);}
}
