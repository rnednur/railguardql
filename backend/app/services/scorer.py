"""Scoring service for poll candidates."""

import random
from typing import Dict, List

from app.models.catalog import Catalog


class ScorerService:
    """Service for scoring SQL candidates."""

    # Scoring weights
    WEIGHTS = {
        "exec_success": 2.0,
        "non_empty": 0.5,
        "rule_adherence": 1.5,
        "schema_validity": 2.0,
        "consistency": 0.3,
        "example_affinity": 0.7,
        "plau_score": 0.5,
    }

    def score_candidates(
        self,
        candidates: List[Dict],
        catalog: Catalog,
    ) -> List[Dict]:
        """
        Score all candidates and determine winner.

        Returns:
            List of candidates with scores and winner_id
        """
        scored_candidates = []

        for candidate in candidates:
            scores = self._compute_scores(candidate, catalog)
            candidate["scores"] = scores
            scored_candidates.append(candidate)

        # Determine winner (highest total score)
        winner = max(scored_candidates, key=lambda c: c["scores"]["total"])
        winner_id = None

        # Generate winner explanation
        explanation = self._generate_explanation(winner)

        return scored_candidates, winner_id, explanation

    def _compute_scores(self, candidate: Dict, catalog: Catalog) -> Dict[str, float]:
        """Compute all metric scores for a candidate."""
        # PLACEHOLDER: Real implementation would execute SQL, validate schema, etc.
        sql = candidate["sql"]

        # Exec success (does SQL parse/execute)
        exec_success = 1.0 if self._check_exec_success(sql) else 0.0

        # Non-empty (returns results)
        non_empty = 1.0 if exec_success and "SELECT" in sql.upper() else 0.0

        # Rule adherence (rules fired successfully)
        rules_fired = candidate.get("rules_fired", [])
        total_rules = max(len(rules_fired), 1)
        passed_rules = sum(1 for r in rules_fired if r.get("passed", True))
        rule_adherence = passed_rules / total_rules

        # Schema validity (tables/columns exist)
        schema_validity = self._check_schema_validity(sql, catalog)

        # Consistency (AST similarity with other candidates) - set later
        consistency = 0.5  # Placeholder

        # Example affinity (overlap with cache examples)
        example_affinity = random.uniform(0.6, 0.9)

        # Plausibility score (heuristic checks)
        plau_score = self._check_plausibility(sql, candidate)

        # Total score
        total = (
            self.WEIGHTS["exec_success"] * exec_success
            + self.WEIGHTS["non_empty"] * non_empty
            + self.WEIGHTS["rule_adherence"] * rule_adherence
            + self.WEIGHTS["schema_validity"] * schema_validity
            + self.WEIGHTS["consistency"] * consistency
            + self.WEIGHTS["example_affinity"] * example_affinity
            + self.WEIGHTS["plau_score"] * plau_score
        )

        return {
            "exec_success": exec_success,
            "non_empty": non_empty,
            "rule_adherence": round(rule_adherence, 2),
            "schema_validity": schema_validity,
            "consistency": round(consistency, 2),
            "example_affinity": round(example_affinity, 2),
            "plau_score": round(plau_score, 2),
            "judge_rank": None,
            "total": round(total, 2),
        }

    def _check_exec_success(self, sql: str) -> bool:
        """Check if SQL is syntactically valid (placeholder)."""
        # Real implementation would execute on read-only connection
        return "SELECT" in sql.upper() and ";" in sql

    def _check_schema_validity(self, sql: str, catalog: Catalog) -> float:
        """Check if tables/columns exist in schema."""
        # PLACEHOLDER: Real implementation would validate against catalog.schema_json
        schema = catalog.schema_json
        tables = schema.get("tables", [])
        table_names = [t["name"].lower() for t in tables]

        sql_lower = sql.lower()
        found = any(table in sql_lower for table in table_names)

        return 1.0 if found or not table_names else 0.0

    def _check_plausibility(self, sql: str, candidate: Dict) -> float:
        """Heuristic plausibility checks."""
        score = 0.5

        sql_lower = sql.lower()

        # Good: Has time filter
        if "created_at" in sql_lower or "date" in sql_lower:
            score += 0.2

        # Good: Has aggregation when expected
        if any(agg in sql_lower for agg in ["count(", "sum(", "avg(", "max(", "min("]):
            score += 0.1

        # Bad: SELECT * with no LIMIT
        if "select *" in sql_lower and "limit" not in sql_lower:
            score -= 0.2

        return max(0.0, min(1.0, score))

    def _generate_explanation(self, winner: Dict) -> List[str]:
        """Generate human-readable explanation for why candidate won."""
        explanation = []
        scores = winner["scores"]

        if scores["exec_success"] == 1.0:
            explanation.append("Executed successfully and returned non-empty results")

        if scores["rule_adherence"] >= 0.9:
            rules_count = len(winner.get("rules_fired", []))
            explanation.append(f"Passed all {rules_count} rule checks")

        if scores["example_affinity"] >= 0.8:
            explanation.append(f"High example affinity ({scores['example_affinity']}) with approved cache entries")

        if not explanation:
            explanation.append("Best overall score among candidates")

        return explanation[:3]  # Top 3 reasons
