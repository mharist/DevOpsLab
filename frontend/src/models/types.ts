export interface SHAPContribution {
  feature: string;
  displayName: string;
  value: number;
  contribution: number;
  description: string;
}

export interface VulnerabilityItem {
  cweId: string;
  name: string;
  status: 'VULNERABLE' | 'SECURE' | 'PASSED';
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'CLEAN';
  evidence: string;
  fix: string;
}

export interface DefectItem {
  category: string;
  type: string;
  severity: 'High' | 'Medium' | 'Low';
  description: string;
  remediation: string;
}

export interface RemediationProposal {
  hasCriticalIssue: boolean;
  actionItems: string[];
  promptEngineeringGuidance: string;
  pipelineGate: string;
}

export interface MetricsSummary {
  locTotal: number;
  locLogical: number;
  cyclomaticComplexity: number;
  cognitiveComplexity: number;
  halsteadVolume: number;
  securityApiDensity: number;
  identifierCount: number;
  tokenEntropy: number;
}

export interface AnalysisResult {
  verdict: 'CRITICAL_VULNERABILITY' | 'SUSPICIOUS_COMPLEXITY' | 'BENIGN';
  verdictLabel: string;
  verdictColor: 'danger' | 'warning' | 'success';
  verdictSummary: string;
  probability: number;
  optimalThreshold: number;
  language: string;
  source: string;
  features: Record<string, any>;
  shapContributions: SHAPContribution[];
  vulnerabilities: VulnerabilityItem[];
  defects: DefectItem[];
  remediation: RemediationProposal;
  metricsSummary: MetricsSummary;
}

export interface CodeSample {
  id: string;
  title: string;
  generator: string;
  language: string;
  isVulnerable: boolean;
  description: string;
  code: string;
}

export interface BenchmarkData {
  totalFunctions: number;
  prevalence: number;
  generators: string[];
  languages: string[];
  vulnerabilityRates: Record<string, { overall: number; python: number; java: number }>;
  defectDistributions: {
    categories: string[];
    human: number[];
    ai: number[];
  };
  topCWEs: Array<{
    cwe: string;
    name: string;
    aiShare: number;
    humanShare: number;
  }>;
  modelEvaluation: {
    modelName: string;
    testSampleSize: number;
    optimalThreshold: number;
    recall: number;
    specificity: number;
    precision: number;
    precisionLift: number;
    prAuc: number;
    confusionMatrix: {
      truePositives: number;
      falseNegatives: number;
      trueNegatives: number;
      falsePositives: number;
    };
  };
}

export interface AuditRecord {
  id: number;
  title: string;
  language: string;
  source: string;
  verdict: string;
  probability: number;
  createdAt: string;
}

export interface AuthResponse {
  message: string;
  username: string;
  token?: string;
}
