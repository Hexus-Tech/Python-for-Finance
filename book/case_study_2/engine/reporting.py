from __future__ import annotations

import json
from pathlib import Path

from engine.persistence import atomic_write_text


def write_notebook_report(summary: dict, output_path: Path) -> Path:
    metrics = summary["metrics"]
    lines = [
        "# Case Study 2 Local Engine Run Report",
        "",
        f"Status: {summary['status']}",
        "",
        "## Run Contract",
        "",
        f"- Run ID: `{summary['run']['run_id']}`",
        f"- Execution key: `{summary['run']['execution_key']}`",
        f"- Idempotency: {summary['run']['idempotency']}",
        f"- Recovery: {summary['run']['recovery']}",
        "",
        "## Key Metrics",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Ending NAV | ${metrics['ending_nav']:,.2f} |",
        f"| Total return | {metrics['total_return']:.2%} |",
        f"| Buy-and-hold return | {metrics['buy_hold_return']:.2%} |",
        f"| Benchmark return | {metrics['benchmark_return']:.2%} |",
        f"| Annual volatility | {metrics['annual_volatility']:.2%} |",
        f"| Sharpe ratio (0% annual risk-free rate) | {metrics['sharpe_ratio']:.2f} |",
        f"| Max drawdown | {metrics['max_drawdown']:.2%} |",
        f"| Trade count | {metrics['trade_count']} |",
        f"| Turnover / average NAV | {metrics['turnover_to_average_nav']:.2f} |",
        "",
        "## Local Artifacts",
        "",
    ]
    for label, artifact in summary["artifacts"].items():
        lines.append(f"- {label}: `{artifact}`")
    lines.extend(
        [
            "",
            "## Health and Alerts",
            "",
            f"- Health status: `{summary['health']['status']}`",
            f"- Alert status: `{summary['alerts']['status']}`",
            f"- Active alerts: {len(summary['alerts']['alerts'])}",
            "",
            "## Limitations",
            "",
            "- The market panel is deterministic generated data, not historical market evidence.",
            "- The execution layer is a dry-run simulator; it does not connect to a broker or exchange.",
            "- Signals are evaluated as educational workflow evidence, not as a recommendation.",
        ]
    )
    report = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {},
        "cells": [{
            "cell_type": "markdown",
            "id": "run-report",
            "metadata": {},
            "source": "\n".join(lines) + "\n",
        }],
    }
    return atomic_write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", output_path)
