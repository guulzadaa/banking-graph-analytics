import {Component} from '@angular/core';
import {bootstrapApplication} from '@angular/platform-browser';
import {provideHttpClient} from '@angular/common/http';
import {RouterOutlet, provideRouter} from '@angular/router';
import {WorkspaceComponent} from './app/workspace.component';
@Component({selector:'app-root',standalone:true,imports:[RouterOutlet],template:'<router-outlet />'})
class AppComponent {}
bootstrapApplication(AppComponent,{providers:[provideHttpClient(),provideRouter([{path:'',redirectTo:'overview',pathMatch:'full'},{path:':page',component:WorkspaceComponent},{path:'**',redirectTo:'overview'}])]}).catch(console.error);
