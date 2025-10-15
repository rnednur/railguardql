"""ChainPoll endpoints."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.dependencies import get_current_user
from app.models.catalog import Catalog
from app.models.poll_candidate import PollCandidate
from app.models.poll_decision import PollDecision
from app.models.poll_round import PollRound, PollStatus
from app.models.poll_score import PollScore
from app.models.user import User
from app.schemas.chainpoll import (
    CandidateDiagnostics,
    CandidateScores,
    DiversityConfig,
    FeedbackResponse,
    GenerateSqlMultiRequest,
    PollCandidateResponse,
    PollRoundResponse,
    SubmitFeedbackRequest,
)
from app.services.scorer import ScorerService
from app.services.sql_generator import SQLGeneratorService

router = APIRouter()


@router.post("/generate", response_model=PollRoundResponse)
async def generate_sql_multi(
    request: GenerateSqlMultiRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate 3 SQL candidates with scoring.

    This is the core ChainPoll endpoint that:
    1. Generates 3 diverse SQL candidates
    2. Scores each candidate
    3. Selects winner with explanation
    """
    # Get catalog
    catalog = db.query(Catalog).filter(Catalog.id == request.catalog_id).first()
    if not catalog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Catalog {request.catalog_id} not found",
        )

    # Use default diversity config if not provided
    diversity_config = request.diversity_config or DiversityConfig()

    # Create poll round
    poll_round = PollRound(
        catalog_id=catalog.id,
        question=request.question,
        playbook_version=1,
        ruleset_version=1,
        diversity_config=diversity_config.model_dump(),
        seeds=diversity_config.decoding.get("seeds", [42, 43, 44]),
        status=PollStatus.GENERATING,
        created_by=current_user.id,
    )
    db.add(poll_round)
    db.flush()

    # Generate candidates
    generator = SQLGeneratorService(db)
    candidates_data = await generator.generate_candidates(
        catalog=catalog,
        question=request.question,
        diversity_config=diversity_config,
        use_rules=request.use_rules,
        use_cache=request.use_cache,
    )

    # Create candidate records
    candidates = []
    for cand_data in candidates_data:
        candidate = PollCandidate(
            poll_round_id=poll_round.id,
            sql_text=cand_data["sql"],
            context_strategy=cand_data["strategy"],
            context_fingerprint=cand_data["context_fingerprint"],
            retrieval_ids=cand_data.get("retrieval_ids", []),
            rules_fired=cand_data.get("rules_fired", []),
            diagnostics=cand_data["diagnostics"],
            result_preview=cand_data.get("result_preview", []),
        )
        db.add(candidate)
        candidates.append((candidate, cand_data))

    db.flush()

    # Score candidates
    scorer = ScorerService()
    candidates_with_scores, winner_candidate, explanation = scorer.score_candidates(
        [c[1] for c in candidates],
        catalog,
    )

    # Save scores
    for i, (candidate_record, cand_data) in enumerate(candidates):
        scores_data = candidates_with_scores[i]["scores"]
        score = PollScore(
            candidate_id=candidate_record.id,
            exec_success=scores_data["exec_success"],
            non_empty=scores_data["non_empty"],
            rule_adherence=scores_data["rule_adherence"],
            schema_validity=scores_data["schema_validity"],
            consistency=scores_data["consistency"],
            example_affinity=scores_data["example_affinity"],
            plau_score=scores_data["plau_score"],
            judge_rank=scores_data.get("judge_rank"),
            total_score=scores_data["total"],
        )
        db.add(score)
        # Attach to candidate for response
        candidate_record.score = score

    # Find winner
    winner_record = max(candidates, key=lambda c: c[0].score.total_score)[0]

    # Update poll status
    poll_round.status = PollStatus.SCORED
    db.commit()
    db.refresh(poll_round)

    # Build response
    candidate_responses = []
    for candidate_record, _ in candidates:
        db.refresh(candidate_record)
        candidate_responses.append(
            PollCandidateResponse(
                id=candidate_record.id,
                sql=candidate_record.sql_text,
                context_strategy=candidate_record.context_strategy,
                diagnostics=CandidateDiagnostics(**candidate_record.diagnostics),
                scores=CandidateScores(
                    exec_success=candidate_record.score.exec_success,
                    non_empty=candidate_record.score.non_empty,
                    rule_adherence=candidate_record.score.rule_adherence,
                    schema_validity=candidate_record.score.schema_validity,
                    consistency=candidate_record.score.consistency,
                    example_affinity=candidate_record.score.example_affinity,
                    plau_score=candidate_record.score.plau_score,
                    judge_rank=candidate_record.score.judge_rank,
                    total=candidate_record.score.total_score,
                ),
                result_preview=candidate_record.result_preview or [],
            )
        )

    return PollRoundResponse(
        poll_id=poll_round.id,
        catalog_id=catalog.id,
        question=request.question,
        status=poll_round.status,
        candidates=candidate_responses,
        winner_id=winner_record.id,
        winner_explanation=explanation,
        created_at=poll_round.created_at,
        created_by=current_user.id,
        playbook_version=poll_round.playbook_version,
        ruleset_version=poll_round.ruleset_version,
    )


@router.post("/{poll_id}/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    poll_id: UUID,
    request: SubmitFeedbackRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Submit user feedback and get rule suggestions.

    This endpoint:
    1. Saves user selection
    2. Analyzes winner vs losers
    3. Proposes DSL rules
    """
    # Get poll round
    poll_round = db.query(PollRound).filter(PollRound.id == poll_id).first()
    if not poll_round:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Poll {poll_id} not found",
        )

    # Check if feedback already exists
    existing_decision = (
        db.query(PollDecision).filter(PollDecision.poll_round_id == poll_id).first()
    )
    if existing_decision:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Feedback already submitted for this poll",
        )

    # Get winner candidate (auto-selected)
    candidates = poll_round.candidates
    winner_candidate = max(candidates, key=lambda c: c.score.total_score if c.score else 0)

    # Create decision
    decision = PollDecision(
        poll_round_id=poll_id,
        winner_candidate_id=winner_candidate.id,
        explanation=["Auto-selected based on highest score"],
        user_selected_candidate_id=request.user_selected_candidate_id,
        user_comment=request.user_comment,
        edited_sql=request.edited_sql,
        created_by=current_user.id,
    )
    db.add(decision)

    # Update poll status
    poll_round.status = PollStatus.DECIDED
    db.commit()
    db.refresh(decision)

    # Generate rule suggestions (placeholder)
    rule_suggestions = []
    if request.propose_rules:
        # TODO: Implement rule extraction service
        pass

    agrees_with_auto = request.user_selected_candidate_id == winner_candidate.id if request.user_selected_candidate_id else False

    return FeedbackResponse(
        decision_id=decision.id,
        poll_id=poll_id,
        winner_candidate_id=winner_candidate.id,
        user_selected_candidate_id=request.user_selected_candidate_id,
        agrees_with_auto=agrees_with_auto,
        rule_suggestions=rule_suggestions,
        created_at=decision.created_at,
    )


@router.get("/{poll_id}", response_model=PollRoundResponse)
async def get_poll(
    poll_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get poll round details."""
    poll_round = (
        db.query(PollRound)
        .filter(PollRound.id == poll_id)
        .first()
    )

    if not poll_round:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Poll {poll_id} not found",
        )

    # Build response
    candidate_responses = []
    winner_record = max(poll_round.candidates, key=lambda c: c.score.total_score if c.score else 0)

    for candidate in poll_round.candidates:
        if candidate.score:
            candidate_responses.append(
                PollCandidateResponse(
                    id=candidate.id,
                    sql=candidate.sql_text,
                    context_strategy=candidate.context_strategy,
                    diagnostics=CandidateDiagnostics(**candidate.diagnostics),
                    scores=CandidateScores(
                        exec_success=candidate.score.exec_success,
                        non_empty=candidate.score.non_empty,
                        rule_adherence=candidate.score.rule_adherence,
                        schema_validity=candidate.score.schema_validity,
                        consistency=candidate.score.consistency,
                        example_affinity=candidate.score.example_affinity,
                        plau_score=candidate.score.plau_score,
                        judge_rank=candidate.score.judge_rank,
                        total=candidate.score.total_score,
                    ),
                    result_preview=candidate.result_preview or [],
                )
            )

    return PollRoundResponse(
        poll_id=poll_round.id,
        catalog_id=poll_round.catalog_id,
        question=poll_round.question,
        status=poll_round.status,
        candidates=candidate_responses,
        winner_id=winner_record.id,
        winner_explanation=["Winner based on highest score"],
        created_at=poll_round.created_at,
        created_by=poll_round.created_by,
        playbook_version=poll_round.playbook_version,
        ruleset_version=poll_round.ruleset_version,
    )
