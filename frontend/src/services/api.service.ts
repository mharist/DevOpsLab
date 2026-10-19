import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import { AnalysisResult, BenchmarkData, CodeSample } from '../models/types';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private readonly baseUrl = 'http://127.0.0.1:5000/api';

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

  checkHealth(): Observable<{ status: string; service: string; version: string; framework: string }> {
    return this.http.get<{ status: string; service: string; version: string; framework: string }>(`${this.baseUrl}/health`);
  }
}
