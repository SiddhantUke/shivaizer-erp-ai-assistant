import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-login',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="box">
      <h1>Shivaizer ERP Assistant</h1>
      <p class="sub">Sign in with your company account</p>
      <label>Username</label>
      <input [(ngModel)]="username" placeholder="e.g. admin_a" />
      <label>Password</label>
      <input [(ngModel)]="password" type="password" placeholder="Password" />
      <button (click)="submit()">Login</button>
      <p class="error" *ngIf="error">{{ error }}</p>
    </div>
  `,
  styles: [`
    .box { max-width: 360px; margin: 80px auto; font-family: Arial, sans-serif; }
    label { display: block; margin-top: 12px; font-size: 13px; }
    input { width: 100%; padding: 8px; margin-top: 4px; box-sizing: border-box; }
    button { width: 100%; margin-top: 16px; padding: 10px; background: #0f766e; color: white; border: none; cursor: pointer; }
    .error { color: #b91c1c; }
    .sub { color: #555; }
  `]
})
export class LoginComponent {
  username = '';
  password = '';
  error = '';

  constructor(private api: ApiService, private router: Router) {}

  submit() {
    this.error = '';
    this.api.login(this.username, this.password).subscribe({
      next: () => this.router.navigate(['/dashboard']),
      error: () => {
        this.error = 'Invalid username or password.';
      }
    });
  }
}
