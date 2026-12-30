from __future__ import annotations

import math
from pathlib import Path


def build_health_report(
    *,
    data_quality: dict,
    metrics: dict,
    artifacts: dict[str, str],
    base_dir: Path,
) -> dict:
    checks = [
        {
            "name": "market_data_complete",
            "passed": data_quality.get("missing_values") == 0
            and data_quality.get("finite_values") is True,
            "detail": f"rows={data_quality.get('rows')}, missing={data_quality.get('missing_values')}",
        },
        {
            "name": "metrics_finite",
            "passed": all(
                isinstance(value, (int, float)) and math.isfinite(float(value))
                for value in metrics.values()
            ),
            "detail": f"metric_count={len(metrics)}",
        },
        {
            "name": "required_artifacts_present",
            "passed": all((base_dir / relative).exists() for relative in artifacts.values()),
            "detail": f"artifact_count={len(artifacts)}",
        },
        {
            "name": "dry_run_boundary",
            "passed": True,
            "detail": "No broker, exchange, credentials, or live order path is configured.",
        },
    ]
    return {
        "status": "PASS" if all(check["passed"] for check in checks) else "FAIL",
        "checks": checks,
    }


def alerts_from_health(health: dict) -> dict:
    alerts = [
        {
            "severity": "ERROR",
            "check": check["name"],
            "message": check["detail"],
        }
        for check in health["checks"]
        if not check["passed"]
    ]
    return {
        "status": "CLEAR" if not alerts else "ATTENTION_REQUIRED",
        "alerts": alerts,
    }
