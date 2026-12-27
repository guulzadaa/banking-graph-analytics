import {Component, OnInit, OnDestroy, inject, NgZone} from '@angular/core';
import {CommonModule} from '@angular/common';
import {FormsModule} from '@angular/forms';
import {ActivatedRoute, Router, RouterLink} from '@angular/router';
import {Subscription, Observable, firstValueFrom} from 'rxjs';
import {ApiService, Account, Auth, User, Tx, TxInput, Dashboard, Preview, Currency} from './api.service';
import {validAmount, validatePdf, validEmail} from './validation';
@Component({selector:'app-workspace',standalone:true,imports:[CommonModule,FormsModule,RouterLink],templateUrl:'./workspace.component.html'})
export class WorkspaceComponent implements OnInit,OnDestroy {
 api=inject(ApiService); route=inject(ActivatedRoute); router=inject(Router); zone=inject(NgZone);
 page='overview'; user:User|null=null; ready=false; busy=false; error=''; notice=''; googleClient='';
 name=''; email=''; password=''; accounts:Account[]=[]; transactions:Tx[]=[]; dashboard:Dashboard|null=null; preview:Preview|null=null; selected:File|null=null;
 currencies:Currency[]=['KZT','USD','EUR']; currency:Currency='KZT'; accountForm:{name:string;type:'bank'|'cash';currency:Currency}={name:'',type:'bank',currency:'KZT'};
 filters={q:'',currency:'',account_id:0,direction:'',category:'',start:'',end:'',sort:'newest'};
 txForm:TxInput=this.blank(); editing:number|null=null; showTx=false; sub?:Subscription;
 nav=[['overview','Overview'],['transactions','Transactions'],['accounts','Accounts & wallets'],['imports','Statement imports'],['graph','Graph explorer'],['assistant','AI assistant']];
 blank():TxInput{return {account_id:0,date:new Date().toISOString().slice(0,10),description:'',category:'',direction:'out',amount:''};}
 ngOnInit(){this.sub=this.route.paramMap.subscribe(p=>{this.page=p.get('page')||'overview';this.error='';this.notice='';if(this.ready)this.refresh();});this.init();}
 ngOnDestroy(){this.sub?.unsubscribe();}
 async init(){try{if(this.api.token)this.user=await firstValueFrom(this.api.get<User>('auth/me'));}catch{this.api.setToken('');}this.ready=true; if(!this.user){this.router.navigate(['/login']);this.loadGoogle();}else{if(['login','register'].includes(this.page))this.router.navigate(['/overview']);else this.refresh();}}
 async run<T>(request:Observable<T>,success:(value:T)=>void){this.busy=true;this.error='';this.notice='';try{success(await firstValueFrom(request));}catch(e:any){const d=e?.error?.detail;this.error=typeof d==='string'?d:Array.isArray(d)?d.map((x:any)=>x.msg).join('; '):'Request failed. Check the API and try again.';if(e.status===401&&this.user){this.api.setToken('');this.user=null;this.router.navigate(['/login']);}}finally{this.busy=false;}}
 async loadGoogle(){try{const cfg=await firstValueFrom(this.api.get<{google_client_id:string}>('auth/config'));this.googleClient=cfg.google_client_id;if(!this.googleClient)return;const existing=document.getElementById('gis');if(!existing){const s=document.createElement('script');s.id='gis';s.src='https://accounts.google.com/gsi/client';s.async=true;s.onload=()=>this.googleButton();document.head.appendChild(s);}else this.googleButton();}catch{/* email login remains available */}}
 googleButton(){const gis=(window as any).google?.accounts?.id;const el=document.getElementById('google-button');if(!gis||!el)return;gis.initialize({client_id:this.googleClient,callback:(r:any)=>this.zone.run(()=>this.run(this.api.post<Auth>('auth/google',{credential:r.credential}),a=>this.signedIn(a)))});gis.renderButton(el,{theme:'outline',size:'large',text:'continue_with'});}
 switchAuth(){this.router.navigate([this.page==='register'?'/login':'/register']);setTimeout(()=>this.googleButton(),100);}
 signedIn(a:Auth){this.api.setToken(a.token);this.user=a.user;this.password='';this.router.navigate(['/overview']);}
 submitAuth(){if(!validEmail(this.email)||this.password.length<8||(this.page==='register'&&!this.name.trim())){this.error='Enter a valid email, a password of at least 8 characters and a name when registering.';return;}const data=this.page==='register'?{name:this.name,email:this.email,password:this.password}:{email:this.email,password:this.password};this.run(this.api.post<Auth>('auth/'+(this.page==='register'?'register':'login'),data),a=>this.signedIn(a));}
 logout(){this.run(this.api.post('auth/logout',{}),()=>{this.api.setToken('');this.user=null;this.accounts=[];this.transactions=[];this.dashboard=null;this.preview=null;this.selected=null;this.showTx=false;this.password='';this.router.navigate(['/login']);setTimeout(()=>this.loadGoogle(),100);});}
 async refresh(){if(!this.user)return;try{this.accounts=await firstValueFrom(this.api.get<Account[]>('accounts'));if(this.page==='transactions')this.loadTransactions();if(this.page==='overview')this.loadDashboard();}catch(e:any){if(e.status===401){this.api.setToken('');this.user=null;this.router.navigate(['/login']);}else this.error='Could not retrieve accounts.';}}
 loadDashboard(){this.run(this.api.get<Dashboard>('dashboard',{currency:this.currency}),d=>this.dashboard=d);}
 addAccount(){if(!this.accountForm.name.trim()){this.error='Account name is required.';return;}this.run(this.api.post<Account>('accounts',this.accountForm),a=>{this.accounts=[...this.accounts,a];this.accountForm.name='';this.notice='Account added.';});}
 loadTransactions(){if(this.filters.start&&this.filters.end&&this.filters.start>this.filters.end){this.error='Start date must precede end date.';return;}this.run(this.api.get<Tx[]>('transactions',this.filters),t=>this.transactions=t);}
 resetFilters(){this.filters={q:'',currency:'',account_id:0,direction:'',category:'',start:'',end:'',sort:'newest'};this.loadTransactions();}
 openTx(t?:Tx){this.editing=t?.id??null;this.txForm=t?{account_id:t.account_id,date:t.date,description:t.description,category:t.category,direction:t.direction,amount:t.amount}:{...this.blank(),account_id:this.accounts[0]?.id||0};this.showTx=true;}
 saveTx(){const t=this.txForm;if(!t.account_id||!t.date||!t.description.trim()||!t.category.trim()||!validAmount(t.amount)){this.error='Complete every field and enter a positive amount with up to two decimal places.';return;}const req=this.editing?this.api.patch<Tx>('transactions/'+this.editing,t):this.api.post<Tx>('transactions',t);this.run(req,()=>{this.showTx=false;this.loadTransactions();});}
 deleteTx(t:Tx){if(confirm('Delete '+t.description+'?'))this.run(this.api.remove('transactions/'+t.id),()=>this.loadTransactions());}
 chooseFile(event:Event){this.selected=(event.target as HTMLInputElement).files?.[0]||null;this.preview=null;this.error=this.selected?validatePdf(this.selected):'';}
 upload(){if(!this.selected){this.error='Choose a file first.';return;}this.error=validatePdf(this.selected);if(this.error)return;this.preview=null;this.run(this.api.preview(this.selected),p=>{this.preview=p;this.notice='Validation complete. No records saved.';});}
 money(v:string){return Number(v).toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});}
}
