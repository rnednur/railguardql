export interface User {
  id: string;
  email: string;
  name: string;
  role: 'viewer' | 'contributor' | 'approver' | 'admin';
  is_active: boolean;
  created_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  name: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

export interface PollCandidate {
  id: string;
  sql: string;
  context_strategy: 'schema_first' | 'example_first' | 'rule_first';
  diagnostics: {
    tables: string[];
    join_path: Array<{ from: string; to: string; condition: string }>;
    rules_fired: Array<{
      id: string;
      type: string;
      description: string;
      passed: boolean;
    }>;
    checks_passed: string[];
    checks_failed: string[];
    errors: string[];
  };
  scores: {
    exec_success: number;
    non_empty: number;
    rule_adherence: number;
    schema_validity: number;
    consistency: number;
    example_affinity: number;
    plau_score: number;
    judge_rank?: number;
    total: number;
  };
  result_preview: Array<Record<string, any>>;
}

export interface PollRound {
  poll_id: string;
  catalog_id: string;
  question: string;
  status: 'generating' | 'scored' | 'decided' | 'stable' | 'failed';
  candidates: PollCandidate[];
  winner_id: string;
  winner_explanation: string[];
  created_at: string;
  created_by: string;
  playbook_version: number;
  ruleset_version: number;
}

export interface GenerateSqlRequest {
  catalog_id: string;
  question: string;
  n_candidates?: number;
  diversity_config?: any;
  use_rules?: boolean;
  use_cache?: boolean;
  enable_judge?: boolean;
}

export interface SubmitFeedbackRequest {
  user_selected_candidate_id: string | null;
  user_comment?: string;
  edited_sql?: string;
  propose_rules?: boolean;
}

export interface Catalog {
  id: string;
  name: string;
  description: string;
  dialect: string;
  table_count?: number;
  rule_count?: number;
  created_at: string;
}
