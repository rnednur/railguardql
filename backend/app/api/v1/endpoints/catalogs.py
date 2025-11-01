"""Catalog endpoints."""

from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.models.catalog import Catalog

router = APIRouter()


@router.get("/")
def list_catalogs(
    db: Session = Depends(get_db),
):
    """List all catalogs."""
    catalogs = db.query(Catalog).all()
    return {"catalogs": catalogs}


@router.get("/{catalog_id}")
def get_catalog(
    catalog_id: UUID,
    db: Session = Depends(get_db),
):
    """Get catalog details."""
    catalog = db.query(Catalog).filter(Catalog.id == catalog_id).first()
    if not catalog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Catalog {catalog_id} not found",
        )
    return catalog
