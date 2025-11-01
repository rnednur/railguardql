"""ChainPoll schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.poll_candidate import ContextStrategy
from app.models.poll_round import PollStatus


class DiversityConfig(BaseModel):
    """Diversity configuration schema."""

    strategies: List[ContextStrategy] = [
        ContextStrategy.SCHEMA_FIRST,
        ContextStrategy.EXAMPLE_FIRST,
        ContextStrategy.RULE_FIRST,
    ]
    retrieval: Dict[str, Any] = Field(
        default={
            "top_k": [3, 5, 2],
            "recency_weight": [0.3, 0.5, 0.2],
            "min_similarity": 0.7,
        }
    )
    decoding: Dict[str, Any] = Field(
        default={"temperatures": [0.2, 0.4, 0.2], "seeds": [42, 43, 44], "max_tokens": 500}
    )


class GenerateSqlMultiRequest(BaseModel):
    """Generate SQL multi request schema."""

    catalog_id: UUID
    question: str = Field(..., min_length=3, max_length=1000)
    n_candidates: int = Field(default=3, ge=1, le=5)
    diversity_config: Optional[DiversityConfig] = None
    use_rules: bool = True
    use_cache: bool = True
    enable_judge: bool = False


class RuleFired(BaseModel):
    """Rule fired schema."""

    id: str
    type: str
    description: str
    passed: bool


class CandidateDiagnostics(BaseModel):
    """Candidate diagnostics schema."""

    tables: List[str]
    join_path: List[Dict[str, str]]
    rules_fired: List[RuleFired]
    checks_passed: List[str]
    checks_failed: List[str]
    errors: List[str] = []


class CandidateScores(BaseModel):
    """Candidate scores schema."""

    exec_success: float
    non_empty: float
    rule_adherence: float
    schema_validity: float
    consistency: float
    example_affinity: float
    plau_score: float
    judge_rank: Optional[int] = None
    total: float


class PollCandidateResponse(BaseModel):
    """Poll candidate response schema."""

    id: UUID
    sql: str
    context_strategy: ContextStrategy
    diagnostics: CandidateDiagnostics
    scores: CandidateScores
    result_preview: List[Dict[str, Any]]


class PollRoundResponse(BaseModel):
    """Poll round response schema."""

    poll_id: UUID
    catalog_id: UUID
    question: str
    status: PollStatus
    candidates: List[PollCandidateResponse]
    winner_id: UUID
    winner_explanation: List[str]
    created_at: datetime
    created_by: Optional[UUID] = None
    playbook_version: int
    ruleset_version: int


class SubmitFeedbackRequest(BaseModel):
    """Submit feedback request schema."""

    user_selected_candidate_id: Optional[UUID] = None
    user_comment: Optional[str] = None
    edited_sql: Optional[str] = None
    propose_rules: bool = True


class CoverageEstimate(BaseModel):
    """Coverage estimate schema."""

    fixes_past_failures: int
    at_risk_regressions: int
    confidence: float
    similar_questions: List[str] = []


class RuleSuggestionResponse(BaseModel):
    """Rule suggestion response schema."""

    id: UUID
    rule_type: str
    dsl_text: str
    rationale: str
    coverage_estimate: CoverageEstimate


class FeedbackResponse(BaseModel):
    """Feedback response schema."""

    decision_id: UUID
    poll_id: UUID
    winner_candidate_id: UUID
    user_selected_candidate_id: Optional[UUID]
    agrees_with_auto: bool
    rule_suggestions: List[RuleSuggestionResponse]
    created_at: datetime
