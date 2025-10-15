"""Rule management endpoints."""

from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.dependencies import get_current_user
from app.models.rule_definition import RuleDefinition, RuleStatus, RuleType
from app.models.user import User

router = APIRouter()


@router.get("/")
def list_rules(
    catalog_id: Optional[UUID] = Query(None),
    rule_type: Optional[RuleType] = Query(None),
    status_filter: Optional[RuleStatus] = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List rules with filtering and pagination."""
    query = db.query(RuleDefinition)

    if catalog_id:
        query = query.filter(RuleDefinition.catalog_id == catalog_id)
    if rule_type:
        query = query.filter(RuleDefinition.rule_type == rule_type)
    if status_filter:
        query = query.filter(RuleDefinition.status == status_filter)

    total = query.count()
    rules = query.offset((page - 1) * limit).limit(limit).all()

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "rules": rules,
    }


@router.get("/{rule_id}")
def get_rule(
    rule_id: UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get rule details."""
    rule = db.query(RuleDefinition).filter(RuleDefinition.id == rule_id).first()
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Rule {rule_id} not found",
        )
    return rule
