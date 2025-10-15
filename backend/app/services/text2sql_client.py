"""Placeholder Text2SQL API client."""

import random
from typing import Any, Dict, List, Optional

import httpx

from app.config import get_settings

settings = get_settings()


class Text2SQLClient:
    """Client for Text2SQL API (placeholder implementation)."""

    def __init__(self):
        self.base_url = settings.text2sql_api_url
        self.api_key = settings.text2sql_api_key
        self.timeout = 30.0

    async def generate_sql(
        self,
        query: str,
        schema: Dict[str, Any],
        examples: List[Dict[str, str]] = None,
        rules: List[Dict[str, Any]] = None,
        dialect: str = "postgresql",
        temperature: float = 0.2,
        seed: int = 42,
        max_tokens: int = 500,
    ) -> Dict[str, Any]:
        """
        Generate SQL from natural language query.

        Args:
            query: Natural language question
            schema: Database schema information
            examples: Few-shot examples
            rules: DSL rules to apply
            dialect: SQL dialect
            temperature: Generation temperature
            seed: Random seed
            max_tokens: Max tokens to generate

        Returns:
            Dict with sql, confidence, reasoning
        """
        # PLACEHOLDER: Replace with actual Text2SQL API call
        # For now, return a mock SQL response

        # Simulate API call
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    f"{self.base_url}/generate",
                    json={
                        "query": query,
                        "schema": schema,
                        "examples": examples or [],
                        "rules": rules or [],
                        "dialect": dialect,
                        "temperature": temperature,
                        "seed": seed,
                        "max_tokens": max_tokens,
                    },
                    headers={"Authorization": f"Bearer {self.api_key}"},
                )

                if response.status_code == 200:
                    return response.json()
                else:
                    # Fallback to mock
                    return self._generate_mock_sql(query, schema, temperature, seed)

            except Exception as e:
                print(f"Text2SQL API error: {e}. Using mock response.")
                return self._generate_mock_sql(query, schema, temperature, seed)

    def _generate_mock_sql(
        self,
        query: str,
        schema: Dict[str, Any],
        temperature: float,
        seed: int,
    ) -> Dict[str, Any]:
        """Generate mock SQL for placeholder."""
        random.seed(seed)

        # Extract tables from schema
        tables = schema.get("tables", [])
        table_names = [t["name"] for t in tables] if tables else ["orders", "customers"]

        # Simple heuristics based on question
        query_lower = query.lower()

        # Determine aggregation
        if "count" in query_lower or "how many" in query_lower:
            agg = "COUNT(*)"
        elif "total" in query_lower or "sum" in query_lower or "revenue" in query_lower:
            agg = "SUM(total)"
        elif "average" in query_lower or "avg" in query_lower:
            agg = "AVG(total)"
        else:
            agg = "*"

        # Determine table
        main_table = table_names[0] if table_names else "orders"

        # Determine grouping
        group_by = ""
        if "by region" in query_lower or "by country" in query_lower:
            group_by = "\nGROUP BY region"
        elif "by customer" in query_lower:
            group_by = "\nGROUP BY customer_id"
        elif "by product" in query_lower:
            group_by = "\nGROUP BY product_id"

        # Time filter
        where_clause = ""
        if "last quarter" in query_lower or "q4" in query_lower:
            where_clause = "\nWHERE created_at >= DATE_TRUNC('quarter', CURRENT_DATE - INTERVAL '1 quarter')"
        elif "last month" in query_lower:
            where_clause = "\nWHERE created_at >= DATE_TRUNC('month', CURRENT_DATE - INTERVAL '1 month')"
        elif "last year" in query_lower:
            where_clause = "\nWHERE created_at >= DATE_TRUNC('year', CURRENT_DATE - INTERVAL '1 year')"

        # Add test filter based on temperature (simulate rule application)
        if temperature < 0.3 and where_clause:
            where_clause += "\n  AND is_test = false"
        elif temperature < 0.3:
            where_clause = "\nWHERE is_test = false"

        # Build SQL
        sql = f"SELECT {agg}\nFROM {main_table}{where_clause}{group_by};"

        # Vary SQL slightly based on seed/temperature for diversity
        if temperature > 0.3:
            # Higher temperature = less optimal SQL
            sql = sql.replace("DATE_TRUNC", "date_trunc").replace("CURRENT_DATE", "now()::date")
            if "is_test" in sql and random.random() > 0.5:
                # Sometimes miss the test filter
                sql = sql.replace("\n  AND is_test = false", "")

        confidence = 0.85 + random.uniform(-0.1, 0.1)
        reasoning = f"Generated SQL for query with temperature={temperature}, seed={seed}"

        return {
            "sql": sql,
            "confidence": round(confidence, 2),
            "reasoning": reasoning,
        }


# Singleton instance
_client: Optional[Text2SQLClient] = None


def get_text2sql_client() -> Text2SQLClient:
    """Get Text2SQL client instance."""
    global _client
    if _client is None:
        _client = Text2SQLClient()
    return _client
