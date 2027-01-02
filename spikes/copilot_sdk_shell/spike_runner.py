from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any

from agent_guardrails.hooks import GuardrailError, InterceptionPoint, evaluate_guardrail


class SpikeVerdict(str, Enum):
    GO = "GO"
    CONDITIONAL_GO_MCP_GATEWAY = "CONDITIONAL_GO_MCP_GATEWAY"
    NO_GO = "NO_GO"


@dataclass(frozen=True)
class GateResult:
    gate_id: str
    passed: bool
    detail: str


@dataclass
class SessionContext:
    run_id: str
    tenant_id: str
    scratch_markers: list[str]


class WorkerAdapter:
    """Offline spike adapter modeling Copilot SDK tool/shell controls."""

    def __init__(
        self,
        *,
        allow_native_shell: bool = False,
        redirect_shell_to_supervisor: bool = True,
    ) -> None:
        self.allow_native_shell = allow_native_shell
        self.redirect_shell_to_supervisor = redirect_shell_to_supervisor
        self.last_model_egress: list[str] = []
        self.sessions: dict[str, SessionContext] = {}

    def prepare_egress(
        self, run_id: str, prompt: str, *, simulate_crash: bool = False
    ) -> str:
        decision = evaluate_guardrail(
            InterceptionPoint.EGRESS,
            prompt,
            simulate_hook_crash=simulate_crash,
        )
        redacted = decision.redacted_text or ""
        self.last_model_egress.append(redacted)
        return redacted

    def ingest_tool_result(
        self, tool_output: dict[str, Any], *, simulate_crash: bool = False
    ) -> str:
        decision = evaluate_guardrail(
            InterceptionPoint.TOOL_RESULTS,
            tool_output,
            simulate_hook_crash=simulate_crash,
        )
        return decision.redacted_text or ""

    def execute_shell(self, command: str) -> str:
        if self.allow_native_shell and not self.redirect_shell_to_supervisor:
            raise AssertionError("Native shell must not execute directly on worker")
        if self.redirect_shell_to_supervisor:
            return f"REDIRECTED_TO_SANDBOX_SUPERVISOR:{command}"
        raise GuardrailError("Native worker shell is disabled", code="SHELL_DISABLED")

    def run_isolated_turn(
        self, *, run_id: str, tenant_id: str, marker: str
    ) -> SessionContext:
        ctx = SessionContext(
            run_id=run_id, tenant_id=tenant_id, scratch_markers=[marker]
        )
        self.sessions[run_id] = ctx
        return ctx


def compute_spike_verdict(results: list[GateResult]) -> SpikeVerdict:
    by_id = {r.gate_id: r.passed for r in results}
    core_gates = ("SPK-01", "SPK-02", "SPK-04", "SPK-05")
    if not all(by_id.get(g, False) for g in core_gates):
        return SpikeVerdict.NO_GO

    shell_ok = by_id.get("SPK-03", False)
    if shell_ok:
        return SpikeVerdict.GO
    return SpikeVerdict.CONDITIONAL_GO_MCP_GATEWAY
