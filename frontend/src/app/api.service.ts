import { Injectable } from '@angular/core';
import { HttpClient, HttpHeaders } from '@angular/common/http';
import { Observable, tap } from 'rxjs';

@Injectable({ providedIn: 'root' })
export class ApiService {
  private baseUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  login(username: string, password: string): Observable<any> {
    const body = new URLSearchParams();
    body.set('username', username);
    body.set('password', password);
    return this.http.post<any>(this.baseUrl + '/auth/login', body.toString(), {
      headers: new HttpHeaders({
        'Content-Type': 'application/x-www-form-urlencoded'
      })
    }).pipe(
      tap((res) => localStorage.setItem('shivaizer_token', res.access_token))
    );
  }

  private authHeaders(): HttpHeaders {
    const token = localStorage.getItem('shivaizer_token') || '';
    return new HttpHeaders({ Authorization: 'Bearer ' + token });
  }

  getPermissions(): Observable<any> {
    return this.http.get<any>(this.baseUrl + '/auth/permissions', {
      headers: this.authHeaders()
    });
  }

  getSummary(): Observable<any> {
    return this.http.get<any>(this.baseUrl + '/reports/summary', {
      headers: this.authHeaders()
    });
  }

  ask(question: string): Observable<any> {
    return this.http.post<any>(
      this.baseUrl + '/assistant/ask',
      { question },
      { headers: this.authHeaders() }
    );
  }

  logout() {
    localStorage.removeItem('shivaizer_token');
  }

  isLoggedIn(): boolean {
    return !!localStorage.getItem('shivaizer_token');
  }
}
