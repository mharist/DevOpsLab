import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../services/api.service';
import { AnalysisResult, BenchmarkData, CodeSample } from '../models/types';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent implements OnInit {
  activeTab: 'inspector' | 'benchmark' | 'matrix' = 'inspector';

  // Code editor state
  codeSnippet: string = '';
  selectedLanguage: 'python' | 'java' = 'python';
  codeSource: 'ai' | 'human' = 'ai';
  selectedSampleId: string = '';

  // Data & loading states
  samples: CodeSample[] = [];
  benchmarkData: BenchmarkData | null = null;
  analysisResult: AnalysisResult | null = null;
  isLoading: boolean = false;
  isBackendConnected: boolean = false;
  errorMessage: string = '';

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.checkBackendHealth();
    this.loadSamples();
    this.loadBenchmark();
  }

  checkBackendHealth(): void {
    this.apiService.checkHealth().subscribe({
      next: (res) => {
        this.isBackendConnected = res.status === 'healthy';
      },
      error: () => {
        this.isBackendConnected = false;
      }
    });
  }

  loadSamples(): void {
    this.apiService.getSamples().subscribe({
      next: (data) => {
        this.samples = data;
        if (data.length > 0) {
          this.loadSample(data[0]);
        }
      },
      error: (err) => {
        console.error('Could not load samples', err);
      }
    });
  }

  loadBenchmark(): void {
    this.apiService.getBenchmark().subscribe({
      next: (data) => {
        this.benchmarkData = data;
      },
      error: (err) => {
        console.error('Could not load benchmark data', err);
      }
    });
  }

  onSampleSelect(event: Event): void {
    const select = event.target as HTMLSelectElement;
    const sample = this.samples.find(s => s.id === select.value);
    if (sample) {
      this.loadSample(sample);
    }
  }

  loadSample(sample: CodeSample): void {
    this.selectedSampleId = sample.id;
    this.codeSnippet = sample.code;
    this.selectedLanguage = sample.language as 'python' | 'java';
    this.codeSource = sample.generator.includes('Human') ? 'human' : 'ai';
    this.analyzeCode();
  }

  analyzeCode(): void {
    if (!this.codeSnippet.trim()) {
      this.errorMessage = 'Please input or select a code snippet to analyze.';
      return;
    }

    this.isLoading = true;
    this.errorMessage = '';

    this.apiService.analyzeCode(this.codeSnippet, this.selectedLanguage, this.codeSource).subscribe({
      next: (res) => {
        this.analysisResult = res;
        this.isLoading = false;
        this.isBackendConnected = true;
      },
      error: (err) => {
        this.isLoading = false;
        this.errorMessage = 'Analysis request failed. Ensure the Flask backend is running on http://127.0.0.1:5000.';
        console.error('Analysis error', err);
      }
    });
  }

  getLineCount(): number {
    return this.codeSnippet ? this.codeSnippet.split('\n').length : 0;
  }

  getRiskPercent(): number {
    return this.analysisResult ? Math.round(this.analysisResult.probability * 100) : 0;
  }

  mathAbs(val: number): number {
    return Math.abs(val);
  }
}
