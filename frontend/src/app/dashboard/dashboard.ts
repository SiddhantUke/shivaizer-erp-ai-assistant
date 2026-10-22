import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { ApiService } from '../api.service';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="page">
      <div class="topbar">
        <h1>Shivaizer ERP Assistant</h1>
        <div>
          <span class="tag" *ngIf="summary">Tenant: {{ summary.tenant_id }}</span>
          <span class="tag" *ngIf="role">Role: {{ role }}</span>
          <button class="logout" (click)="logout()">Logout</button>
        </div>
      </div>

      <p class="error" *ngIf="error">{{ error }}</p>

      <div class="cards" *ngIf="summary">
        <div class="card" *ngIf="summary.sales">
          <h3>Total Sales</h3>
          <p class="big">{{ money(summary.sales.total_sales) }}</p>
          <p class="sub">{{ summary.sales.order_count }} eligible orders</p>
        </div>
        <div class="card" *ngIf="summary.purchase">
          <h3>Total Purchases</h3>
          <p class="big">{{ money(summary.purchase.total_purchases) }}</p>
          <p class="sub">Approved / received orders</p>
        </div>
        <div class="card" *ngIf="summary.margin">
          <h3>Sales Margin</h3>
          <p class="big">{{ money(summary.margin.sales_margin) }}</p>
          <p class="sub">Restricted - authorised roles only</p>
        </div>
        <div class="card" *ngIf="summary.inventory">
          <h3>Low Stock Items</h3>
          <p class="big">{{ summary.inventory.low_stock_items }}</p>
          <p class="sub">Below reorder level</p>
        </div>
      </div>

      <div class="assistant">
        <h2>Ask the Assistant</h2>
        <div class="chips">
          <button *ngFor="let q of examples" (click)="askExample(q)">{{ q }}</button>
        </div>
        <div class="askrow">
          <input [(ngModel)]="question" placeholder="Type your question..." (keyup.enter)="askNow()" />
          <button class="askbtn" (click)="askNow()">Ask</button>
        </div>
        <div class="answer" *ngIf="answer">
          <p [class.denied]="answer.allowed === false">{{ answer.answer }}</p>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .page { max-width: 900px; margin: 24px auto; font-family: Arial, sans-serif; padding: 0 16px; }
    .topbar { display: flex; justify-content: space-between; align-items: center; }
    .tag { background: #eef2ff; padding: 4px 8px; border-radius: 4px; margin-right: 8px; font-size: 12px; }
    .logout { padding: 6px 12px; cursor: pointer; }
    .cards { display: flex; gap: 12px; flex-wrap: wrap; margin-top: 16px; }
    .card { border: 1px solid #ddd; border-radius: 8px; padding: 16px; min-width: 180px; flex: 1; }
    .card h3 { margin: 0 0 8px 0; color: #555; font-size: 14px; }
    .big { font-size: 26px; font-weight: bold; margin: 0; }
    .sub { color: #777; font-size: 12px; }
    .assistant { margin-top: 32px; border-top: 1px solid #eee; padding-top: 16px; }
    .chips button { margin: 0 8px 8px 0; padding: 6px 10px; border-radius: 12px; border: 1px solid #ccc; background: #f8fafc; cursor: pointer; }
    .askrow { display: flex; gap: 8px; margin-top: 8px; }
    .askrow input { flex: 1; padding: 10px; }
    .askbtn { padding: 10px 20px; background: #0f766e; color: white; border: none; cursor: pointer; }
    .answer { background: #f0fdf9; border: 1px solid #99e5d5; border-radius: 8px; padding: 12px; margin-top: 12px; }
    .answer .denied { color: #b91c1c; }
    .error { color: #b91c1c; }
  `]
})
export class DashboardComponent implements OnInit {
  summary: any = null;
  role = '';
  error = '';
  question = '';
  answer: any = null;
  examples = [
    'What are our total sales?',
    'Which items are low on stock?',
    'Who are our top vendors?',
    'What is our sales margin?'
  ];

  constructor(private api: ApiService, private router: Router) {}

  ngOnInit() {
    this.api.getSummary().subscribe({
      next: (data) => { this.summary = data; },
      error: () => { this.error = 'Could not load the dashboard. Please login again.'; }
    });
    this.api.getPermissions().subscribe({
      next: (data) => { this.role = data.role; },
      error: () => {}
    });
  }

  money(value: number): string {
    return 'Rs. ' + Number(value).toLocaleString('en-IN');
  }

  askExample(q: string) {
    this.question = q;
    this.askNow();
  }

  askNow() {
    if (!this.question.trim()) { return; }
    this.api.ask(this.question).subscribe({
      next: (data) => { this.answer = data; },
      error: () => {
        this.answer = { answer: 'The assistant could not answer right now.', allowed: false };
      }
    });
  }

  logout() {
    this.api.logout();
    this.router.navigate(['/login']);
  }
}
