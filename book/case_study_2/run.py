from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from engine.data import generate_market_data, load_config, validate_market_data
from engine.evaluation import evaluate
from engine.execution import CostModel
from engine.features import build_features
from engine.health import alerts_from_health, build_health_report
from engine.logging_utils import StructuredEventLog, close_logger, configure_logger
from engine.persistence import content_hash, prepare_output_dirs, write_frame, write_json
from engine.portfolio import Portfolio
from engine.reporting import write_notebook_report
from engine.risk import RiskManager
from engine.strategy import raw_target_weight


BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config" / "system_config.json"
PUBLICATION_ROOT = BASE_DIR.parent
DEFAULT_OUTPUT_DIR = PUBLICATION_ROOT.parent / "outputs" / "case-study-2" / "engine"


def _artifact_label(path: Path) -> str:
    try:
        return path.relative_to(BASE_DIR).as_posix()
    except ValueError:
        return path.as_posix()


def run_case_study(output_dir: Path | None = None) -> dict:
    config = load_config(CONFIG_PATH)
    base_dir = (DEFAULT_OUTPUT_DIR if output_dir is None else Path(output_dir)).resolve()
    if base_dir == PUBLICATION_ROOT or PUBLICATION_ROOT in base_dir.parents:
        raise ValueError("Generated output must be outside the book publication tree.")
    paths = prepare_output_dirs(base_dir)
    logger = configure_logger(paths["reports"] / "engine.log")
    execution_key = content_hash(config)
    run_id = f"case-study-2-{execution_key[:12]}"
    state_path = paths["reports"] / "run_state.json"
    event_path = paths["reports"] / "events.jsonl"
    event_log = StructuredEventLog(event_path, run_id)
    current_phase = "initialized"

    def record_state(status: str, phase: str, error_type: str | None = None) -> None:
        state = {
            "run_id": run_id,
            "execution_key": execution_key,
            "status": status,
            "last_successful_phase": phase,
            "artifact_write_policy": "atomic_replace",
            "restart_policy": "rerun_the_same_execution_key_from_the_project_root",
        }
        if error_type:
            state["error_type"] = error_type
        write_json(state, state_path)

    record_state("RUNNING", "initialized")
    event_log.emit("run_started", "initialized", execution_key=execution_key)
    logger.info("Starting Case Study 2 local engine preview run_id=%s", run_id)

    try:
        market_data = generate_market_data(config)
        quality = validate_market_data(market_data)
        features = build_features(market_data, config)
        current_phase = "data_validated"
        record_state("RUNNING", current_phase)
        event_log.emit("data_validated", "data", rows=quality["rows"])

        cost_model = CostModel(
            commission_bps=float(config["commission_bps"]),
            slippage_bps=float(config["slippage_bps"]),
        )
        portfolio = Portfolio(
            initial_cash=float(config["initial_cash"]),
            min_trade_notional=float(config["min_trade_notional"]),
        )
        risk_manager = RiskManager(config)

        decisions: list[dict] = []
        equity_rows: list[dict] = []
        queued_target_weight = 0.0
        queued_reason = "initial_flat"

        for row in features.itertuples(index=False):
            date = row.date.date().isoformat()
            close = float(row.close)
            drawdown_before = portfolio.drawdown(close)
            execution = portfolio.trade_to_weight(
                date=date,
                target_weight=queued_target_weight,
                price=close,
                cost_model=cost_model,
                reason=queued_reason,
                rebalance_tolerance=float(config["rebalance_tolerance"]),
            )

            nav = portfolio.nav(close)
            current_weight = 0.0 if nav == 0 else (portfolio.units * close) / nav
            raw_weight, signal_reason = raw_target_weight(pd.Series(row._asdict()), config)
            risk_decision = risk_manager.apply(
                raw_weight,
                signal_reason,
                pd.Series(row._asdict()),
                drawdown_before,
            )
            queued_target_weight = risk_decision.target_weight
            queued_reason = risk_decision.reason

            decisions.append(
                {
                    "date": date,
                    "close": close,
                    "raw_signal_reason": signal_reason,
                    "next_target_weight": queued_target_weight,
                    "risk_reason": risk_decision.reason,
                    "executed_target_weight": execution["target_weight"],
                    "trade_executed": execution["trade_executed"],
                    "side": execution["side"],
                    "current_weight_after_trade": current_weight,
                    "nav": nav,
                    "drawdown": portfolio.drawdown(close),
                }
            )
            equity_rows.append(
                {
                    "date": date,
                    "close": close,
                    "benchmark_close": float(row.benchmark_close),
                    "cash": portfolio.cash,
                    "units": portfolio.units,
                    "nav": nav,
                    "current_weight": current_weight,
                }
            )

        decisions_frame = pd.DataFrame(decisions)
        equity_curve = pd.DataFrame(equity_rows)
        trades = pd.DataFrame(portfolio.trade_records())
        if trades.empty:
            trades = pd.DataFrame(
                columns=[
                    "date",
                    "side",
                    "units",
                    "fill_price",
                    "notional",
                    "commission",
                    "cash_after",
                    "units_after",
                    "reason",
                ]
            )
        metrics = evaluate(equity_curve, trades)
        current_phase = "simulation_completed"
        record_state("RUNNING", current_phase)
        event_log.emit("simulation_completed", "simulation", trades=metrics["trade_count"])

        primary_artifacts = {
            "market_data": _artifact_label(write_frame(market_data, paths["data"] / "market_data.csv")),
            "features": _artifact_label(write_frame(features, paths["reports"] / "features.csv")),
            "decisions": _artifact_label(write_frame(decisions_frame, paths["reports"] / "decisions.csv")),
            "trades": _artifact_label(write_frame(trades, paths["reports"] / "trades.csv")),
            "equity_curve": _artifact_label(write_frame(equity_curve, paths["reports"] / "equity_curve.csv")),
            "engine_log": _artifact_label(paths["reports"] / "engine.log"),
            "events": _artifact_label(event_path),
            "run_state": _artifact_label(state_path),
        }
        health = build_health_report(
            data_quality=quality,
            metrics=metrics,
            artifacts=primary_artifacts,
            base_dir=base_dir,
        )
        alerts = alerts_from_health(health)
        health_path = write_json(health, paths["reports"] / "health.json")
        alerts_path = write_json(alerts, paths["reports"] / "alerts.json")
        current_phase = "health_checked"
        record_state("RUNNING", current_phase)
        artifacts = {
            **primary_artifacts,
            "health": _artifact_label(health_path),
            "alerts": _artifact_label(alerts_path),
            "summary_json": _artifact_label(paths["reports"] / "summary.json"),
            "run_report": _artifact_label(paths["reports"] / "run_report.ipynb"),
        }
        current_phase = "validated_and_persisted"
        record_state("COMPLETED", current_phase)
        event_log.emit(
            "health_checks_completed",
            "observability",
            status=health["status"],
            alert_count=len(alerts["alerts"]),
        )

        summary = {
            "status": "PASS" if health["status"] == "PASS" else "REVISION_REQUIRED",
            "title": "Case Study 2. Building a Local Quantitative Trading Engine",
            "run": {
                "run_id": run_id,
                "execution_key": execution_key,
                "idempotency": "The same configuration replaces the same artifact set atomically.",
                "recovery": "RUNNING or FAILED state is resolved by rerunning the same execution key.",
            },
            "config": config,
            "data_quality": quality,
            "metrics": metrics,
            "health": health,
            "alerts": alerts,
            "artifacts": artifacts,
            "safety": {
                "live_trading": False,
                "broker_or_exchange_connection": False,
                "credentials_required": False,
                "cloud_services_required": False,
                "execution_mode": "deterministic_dry_run",
            },
        }
        write_json(summary, paths["reports"] / "summary.json")
        write_notebook_report(summary, paths["reports"] / "run_report.ipynb")
        event_log.emit("run_completed", "complete", status=summary["status"])
        logger.info("Completed local engine preview with %s trades", metrics["trade_count"])
        return summary
    except Exception as exc:
        record_state("FAILED", current_phase, type(exc).__name__)
        event_log.emit("run_failed", "failure", level="ERROR", error_type=type(exc).__name__)
        logger.exception("Local engine preview failed")
        raise
    finally:
        close_logger(logger)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the local educational dry-run engine.")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    arguments = parser.parse_args()
    result = run_case_study(arguments.output_dir)
    print(result["title"])
    print(f"Status: {result['status']}")
    print(f"Ending NAV: {result['metrics']['ending_nav']:.2f}")
    print(f"Total return: {result['metrics']['total_return']:.2%}")
    print(f"Trades: {result['metrics']['trade_count']}")
