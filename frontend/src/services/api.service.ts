import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { AnalysisResult, AuditRecord, AuthResponse, BenchmarkData, CodeSample } from '../models/types';

function resolveApiBaseUrl(): string {
  if (typeof window !== 'undefined' && window.location) {
    const { hostname, protocol } = window.location;
    // GitHub Codespaces forwards ports on separate subdomains (-4200 -> -8000 for PHP gateway)
    if (hostname.endsWith('.app.github.dev')) {
      return `${protocol}//${hostname.replace('-4200.', '-8000.')}/api`;
    }
    // Works for localhost, 127.0.0.1, and AWS EC2 Public IP/DNS
    if (hostname) {
      return `${protocol}//${hostname}:8000/api`;
    }
  }
  return 'http://127.0.0.1:8000/api';
}

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private readonly baseUrl = resolveApiBaseUrl();

  constructor(private http: HttpClient) {}

  analyzeCode(code: string, language: string = 'python', source: string = 'ai'): Observable<AnalysisResult> {
    return this.http.post<AnalysisResult>(`${this.baseUrl}/analyze`, {
      code,
      language,
      source
    });
  }

  getSamples(): Observable<CodeSample[]> {
    return this.http.get<CodeSample[]>(`${this.baseUrl}/samples`);
  }

  getBenchmark(): Observable<BenchmarkData> {
    return this.http.get<BenchmarkData>(`${this.baseUrl}/benchmark`);
  }

  checkHealth(): Observable<{ status: string; service: string; phpVersion?: string }> {
    return this.http.get<{ status: string; service: string; phpVersion?: string }>(`${this.baseUrl}/health`);
  }

  register(username: string, password: string): Observable<AuthResponse> {
    return this.http.post<AuthResponse>(`${this.baseUrl}/auth/register`, { username, password });
  }

  login(username: string, password: string): Observable<AuthResponse> {
    return this.http.post<AuthResponse>(`${this.baseUrl}/auth/login`, { username, password });
  }

  getRecords(): Observable<AuditRecord[]> {
    return this.http.get<AuditRecord[]>(`${this.baseUrl}/records`);
  }
}
