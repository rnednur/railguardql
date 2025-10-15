"""SQL generation service with 3-strategy diversity."""

import hashlib
from typing import Dict, List
from uuid import UUID

from sqlalchemy.orm import Session

from app.models.catalog import Catalog
from app.models.poll_candidate import ContextStrategy
from app.models.rule_definition import RuleDefinition, RuleStatus
from app.schemas.chainpoll import DiversityConfig
from app.services.text2sql_client import get_text2sql_client


class SQLGeneratorService:
    """Service for generating SQL with multiple strategies."""

    def __init__(self, db: Session):
        self.db = db
        self.text2sql_client = get_text2sql_client()

    async def generate_candidates(
        self,
        catalog: Catalog,
        question: str,
        diversity_config: DiversityConfig,
        use_rules: bool = True,
        use_cache: bool = True,
    ) -> List[Dict]:
        """
        Generate 3 SQL candidates with different strategies.

        Returns:
            List of candidate dicts with sql, strategy, diagnostics
        """
        candidates = []

        # Get active rules for this catalog
        rules = []
        if use_rules:
            rules = (
                self.db.query(RuleDefinition)
                .filter(
                    RuleDefinition.catalog_id == catalog.id,
                    RuleDefinition.status == RuleStatus.PUBLISHED,
                )
                .order_by(RuleDefinition.priority.desc())
                .all()
            )

        # Get schema
        schema = catalog.schema_json

        # Generate 3 candidates with different strategies
        strategies = diversity_config.strategies
        retrieval_config = diversity_config.retrieval
        decoding_config = diversity_config.decoding

        for i, strategy in enumerate(strategies[:3]):  # Max 3
            # Get strategy-specific parameters
            temperature = decoding_config.get("temperatures", [0.2, 0.4, 0.2])[i]
            seed = decoding_config.get("seeds", [42, 43, 44])[i]
            top_k = retrieval_config.get("top_k", [3, 5, 2])[i]

            # Build context based on strategy
            context = self._build_context(strategy, schema, rules, [], top_k)

            # Generate SQL
            result = await self.text2sql_client.generate_sql(
                query=question,
                schema=schema,
                examples=context.get("examples", []),
                rules=context.get("rules", []),
                dialect=catalog.dialect.value,
                temperature=temperature,
                seed=seed,
            )

            # Create candidate
            candidate = {
                "sql": result["sql"],
                "strategy": strategy,
                "context_fingerprint": self._compute_fingerprint(
                    question, context, temperature, seed
                ),
                "rules_fired": context.get("rules_used", []),
                "retrieval_ids": context.get("retrieval_ids", []),
                "diagnostics": {
                    "tables": self._extract_tables(result["sql"]),
                    "join_path": [],
                    "rules_fired": context.get("rules_used", []),
                    "checks_passed": [],
                    "checks_failed": [],
                    "errors": [],
                },
                "result_preview": [],
            }

            candidates.append(candidate)

        return candidates

    def _build_context(
        self,
        strategy: ContextStrategy,
        schema: Dict,
        rules: List[RuleDefinition],
        examples: List[Dict],
        top_k: int,
    ) -> Dict:
        """Build context based on strategy."""
        if strategy == ContextStrategy.SCHEMA_FIRST:
            # Emphasis on schema structure
            return {
                "examples": examples[:min(2, top_k)],  # Fewer examples
                "rules": [{"type": r.rule_type.value, "dsl": r.dsl_text} for r in rules[:5]],
                "rules_used": [
                    {"id": str(r.id), "type": r.rule_type.value, "description": r.description or "", "passed": True}
                    for r in rules[:5]
                ],
                "retrieval_ids": [],
            }
        elif strategy == ContextStrategy.EXAMPLE_FIRST:
            # Emphasis on examples
            return {
                "examples": examples[:top_k],  # More examples
                "rules": [{"type": r.rule_type.value, "dsl": r.dsl_text} for r in rules[:3]],
                "rules_used": [
                    {"id": str(r.id), "type": r.rule_type.value, "description": r.description or "", "passed": True}
                    for r in rules[:3]
                ],
                "retrieval_ids": [],
            }
        else:  # RULE_FIRST
            # Emphasis on rules
            return {
                "examples": examples[:min(3, top_k)],
                "rules": [{"type": r.rule_type.value, "dsl": r.dsl_text} for r in rules],
                "rules_used": [
                    {"id": str(r.id), "type": r.rule_type.value, "description": r.description or "", "passed": True}
                    for r in rules
                ],
                "retrieval_ids": [],
            }

    def _compute_fingerprint(self, question: str, context: Dict, temperature: float, seed: int) -> str:
        """Compute context fingerprint for reproducibility."""
        content = f"{question}|{len(context.get('rules', []))}|{temperature}|{seed}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    def _extract_tables(self, sql: str) -> List[str]:
        """Extract table names from SQL (simple heuristic)."""
        sql_upper = sql.upper()
        tables = []

        # Find FROM clause
        if "FROM" in sql_upper:
            after_from = sql[sql_upper.index("FROM") + 4 :].strip()
            # Extract first word (table name)
            table = after_from.split()[0].strip().rstrip(";,")
            tables.append(table.lower())

        # Find JOIN clauses
        if "JOIN" in sql_upper:
            parts = sql_upper.split("JOIN")
            for part in parts[1:]:
                words = part.strip().split()
                if words:
                    table = words[0].strip().rstrip(";,")
                    tables.append(table.lower())

        return list(set(tables))
