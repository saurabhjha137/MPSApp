import 'zone.js';
import { provideHttpClient, withInterceptors, HttpInterceptorFn } from '@angular/common/http';
import { bootstrapApplication } from '@angular/platform-browser';
import { importProvidersFrom } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { AppComponent } from './app/app.component';

const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = localStorage.getItem('mps_customer_token');
  const isProtected = !req.url.includes('/auth/') &&
    !req.url.match(/\/api\/(products|categories)/);
  if (token && isProtected) {
    req = req.clone({ setHeaders: { Authorization: `Bearer ${token}` } });
  }
  return next(req);
};

bootstrapApplication(AppComponent, {
  providers: [
    provideHttpClient(withInterceptors([authInterceptor])),
    importProvidersFrom(FormsModule),
  ]
}).catch((err) => console.error(err));
