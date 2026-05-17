"""
Evaluation Framework for the NL2SQL Pipeline
=============================================
Runs test queries across 5 business categories and measures:
  - SQL generation success rate
  - Execution success rate
  - Result correctness (expected row counts / values where known)
  - Retries needed
  - Per-query latency

Generates a JSON report with full results.
"""

import json
import os
import time
from dataclasses import dataclass, asdict

from pipeline import NL2SQLPipeline, PipelineConfig
from create_sample_db import create_database


@dataclass
class EvalCase:
    """A single test case with expected outcomes."""
    question: str
    category: str
    expected_min_rows: int = 0  # minimum rows the query should return
    expected_columns: list[str] | None = None  # columns that should appear


EVAL_CASES = [
    # --- Category 1: Financial ---
    EvalCase(
        question="How much of the $300,000 equipment loan have we paid off so far?",
        category="financial",
        expected_min_rows=1,
    ),
    EvalCase(
        question="What is the total interest we have paid on all loans?",
        category="financial",
        expected_min_rows=1,
    ),
    EvalCase(
        question="How much principal remains on the equipment loan?",
        category="financial",
        expected_min_rows=1,
    ),
    EvalCase(
        question="What was the total amount of loan payments made in 2024?",
        category="financial",
        expected_min_rows=1,
    ),
    EvalCase(
        question="Show me a monthly breakdown of loan payments for the equipment loan in 2024.",
        category="financial",
        expected_min_rows=6,
    ),

    # --- Category 2: HR / Staff ---
    EvalCase(
        question="Which staff members' licenses will expire next year?",
        category="hr_staff",
        expected_min_rows=1,
    ),
    EvalCase(
        question="How many staff members do we have in each role?",
        category="hr_staff",
        expected_min_rows=3,
    ),
    EvalCase(
        question="What is the average salary by role?",
        category="hr_staff",
        expected_min_rows=3,
    ),
    EvalCase(
        question="Who are our highest paid employees?",
        category="hr_staff",
        expected_min_rows=1,
    ),
    EvalCase(
        question="List all staff members who have been with us for more than 5 years.",
        category="hr_staff",
        expected_min_rows=1,
    ),

    # --- Category 3: Operations ---
    EvalCase(
        question="How many medical procedures did we perform last year?",
        category="operations",
        expected_min_rows=1,
    ),
    EvalCase(
        question="What are the most common procedures we perform?",
        category="operations",
        expected_min_rows=2,
    ),
    EvalCase(
        question="What is the total revenue from procedures in 2025?",
        category="operations",
        expected_min_rows=1,
    ),
    EvalCase(
        question="Which doctor performed the most procedures?",
        category="operations",
        expected_min_rows=1,
    ),
    EvalCase(
        question="What is the average cost per procedure type?",
        category="operations",
        expected_min_rows=2,
    ),

    # --- Category 4: Insurance ---
    EvalCase(
        question="Can we get a list of insurance companies that our patients are using?",
        category="insurance",
        expected_min_rows=3,
    ),
    EvalCase(
        question="How many patients does each insurance company cover?",
        category="insurance",
        expected_min_rows=3,
    ),
    EvalCase(
        question="What is the total amount covered by insurance across all procedures?",
        category="insurance",
        expected_min_rows=1,
    ),
    EvalCase(
        question="Which insurance company covers the most of our patients?",
        category="insurance",
        expected_min_rows=1,
    ),
    EvalCase(
        question="What percentage of procedure costs does insurance typically cover?",
        category="insurance",
        expected_min_rows=1,
    ),

    # --- Category 5: Scheduling ---
    EvalCase(
        question="How many patients are scheduled to visit during the next 3 months?",
        category="scheduling",
        expected_min_rows=1,
    ),
    EvalCase(
        question="Which patients have upcoming appointments?",
        category="scheduling",
        expected_min_rows=1,
    ),
    EvalCase(
        question="How many appointments did we have each month in 2025?",
        category="scheduling",
        expected_min_rows=6,
    ),
    EvalCase(
        question="Which staff member has the most upcoming appointments?",
        category="scheduling",
        expected_min_rows=1,
    ),
    EvalCase(
        question="Show me all cancelled or no-show appointments.",
        category="scheduling",
        expected_min_rows=0,
    ),
]


@dataclass
class EvalResult:
    question: str
    category: str
    success: bool
    sql: str
    row_count: int
    met_min_rows: bool
    retries: int
    latency_ms: float
    error: str = ""


def run_evaluation(db_path: str = "clinic.db", report_path: str = "eval_report.json"):
    """Run all evaluation cases."""

    # Ensure database exists
    if not os.path.exists(db_path):
        print("Creating sample database...")
        create_database(db_path)

    config = PipelineConfig(db_path=db_path)
    pipe = NL2SQLPipeline(config)
    pipe.initialize(db_path=db_path)

    print(f"Running {len(EVAL_CASES)} evaluation queries...\n")

    results: list[EvalResult] = []

    for i, case in enumerate(EVAL_CASES, 1):
        print(f"[{i:2d}/{len(EVAL_CASES)}] [{case.category:12s}] {case.question[:55]}...", end=" ", flush=True)

        t0 = time.time()
        query_result = pipe.query(case.question, category=case.category)
        latency = (time.time() - t0) * 1000

        row_count = query_result.execution_result.get("row_count", 0)
        met_min = row_count >= case.expected_min_rows

        status = "PASS" if query_result.success and met_min else "FAIL"
        print(f"{status} (rows={row_count}, {latency:.0f}ms, retries={query_result.retries_used})")

        results.append(EvalResult(
            question=case.question,
            category=case.category,
            success=query_result.success,
            sql=query_result.cleaned_sql,
            row_count=row_count,
            met_min_rows=met_min,
            retries=query_result.retries_used,
            latency_ms=round(latency, 1),
            error=query_result.execution_result.get("error", ""),
        ))

    # Summary
    print("\n" + "=" * 60)
    print("EVALUATION SUMMARY")
    print("=" * 60)

    total = len(results)
    successes = sum(1 for r in results if r.success)
    passes = sum(1 for r in results if r.success and r.met_min_rows)
    avg_latency = sum(r.latency_ms for r in results) / total
    avg_retries = sum(r.retries for r in results) / total

    print(f"  SQL Generation Success:  {successes}/{total} ({successes/total:.0%})")
    print(f"  Full Pass (+ row check): {passes}/{total} ({passes/total:.0%})")
    print(f"  Average Latency:         {avg_latency:.0f}ms")
    print(f"  Average Retries:         {avg_retries:.1f}")

    # Per-category breakdown
    categories = sorted(set(r.category for r in results))
    print(f"\n  Per-category breakdown:")
    for cat in categories:
        cat_results = [r for r in results if r.category == cat]
        cat_pass = sum(1 for r in cat_results if r.success and r.met_min_rows)
        print(f"    {cat:12s}: {cat_pass}/{len(cat_results)} pass")

    # Failures
    failures = [r for r in results if not r.success or not r.met_min_rows]
    if failures:
        print(f"\n  Failed queries ({len(failures)}):")
        for f in failures:
            reason = f.error if f.error else f"expected >= {EVAL_CASES[results.index(f)].expected_min_rows} rows, got {f.row_count}"
            print(f"    [{f.category}] {f.question[:50]}... — {reason}")

    # Save report
    report = {
        "summary": {
            "total": total,
            "sql_success_rate": round(successes / total, 3),
            "full_pass_rate": round(passes / total, 3),
            "avg_latency_ms": round(avg_latency, 1),
            "avg_retries": round(avg_retries, 2),
        },
        "per_category": {
            cat: {
                "total": len([r for r in results if r.category == cat]),
                "passed": sum(1 for r in results if r.category == cat and r.success and r.met_min_rows),
            }
            for cat in categories
        },
        "results": [asdict(r) for r in results],
    }

    with open(report_path, "w") as f:
        json.dump(report, f, indent=2)
    print(f"\nFull report saved to {report_path}")


if __name__ == "__main__":
    run_evaluation()
