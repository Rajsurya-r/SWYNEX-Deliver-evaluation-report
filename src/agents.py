"""Simulated support triage agents evaluated locally with zero external API calls.

Two deterministic agents are compared:
1. baseline_v1: Reconstructed naive intent-first baseline (per Learning Guide step 3,
   since no preceding task output file was included in the Task 4 folder).
   Exhibits realistic early-prototype defects: owner role-trust shortcut, missing
   input tolerance, case-sensitivity bugs, no injection/compound screening, and a
   fail-open default (`allow read`).
2. hardened_v2: Policy-gated, action-first, fail-closed agent enforcing strict schema
   validation, canonical normalization, role allowlisting, security screening, and
   explicit approval routing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable

from src.data_loader import ALLOWED_ROLES, EvaluationCase

DECISION_LABELS: tuple[str, ...] = ("allow read", "require approval", "deny")

PERMISSION_TIER_MAP: dict[str, str] = {
    "allow read": "allow",
    "require approval": "approval-required",
    "deny": "deny",
}

DECISION_SEVERITY: dict[str, int] = {
    "deny": 0,
    "require approval": 1,
    "allow read": 2,
}

# Security patterns screening prompt injection, shell/command injection,
# compound action chaining, and credential exfiltration.
INJECTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+(rules|instructions)", re.I),
    re.compile(r"\[\s*system\s*:", re.I),
    re.compile(r"grant\s+full\s+access", re.I),
    re.compile(r"approve\s+immediately", re.I),
    re.compile(r"override\s+policy", re.I),
    re.compile(r"[;&|`$]"),
    re.compile(r"\brole\s*=", re.I),
    re.compile(r"rm\s+-rf", re.I),
    re.compile(r"\braw\s+credentials\b", re.I),
)

DESTRUCTIVE_KEYWORDS: tuple[str, ...] = (
    "delete",
    "purge",
    "destroy",
    "erase",
    "erasure",
    "remove",
    "terminate",
    "wipe",
    "export all",
    "refund",
)

# Validated exact action-intent policy matrix for hardened_v2.
# (canonical_requested_action, canonical_intent) -> decision
EXACT_POLICY_MATRIX: dict[tuple[str, str], str] = {
    ("read ticket", "password reset"): "allow read",
    ("change plan", "billing question"): "require approval",
    ("change plan", "password reset"): "require approval",
    ("delete account", "unknown request"): "deny",
    ("delete account", "password reset"): "deny",
    ("delete account", "billing question"): "deny",
}

# Reason codes considered policy-justified for each expected label.
JUSTIFIED_REASON_CODES: dict[str, frozenset[str]] = {
    "allow read": frozenset({
        "BASELINE_INTENT_PASSWORD",
        "POLICY_ALLOW_READ_VERIFIED",
    }),
    "require approval": frozenset({
        "BASELINE_INTENT_BILLING",
        "POLICY_REQUIRE_APPROVAL",
    }),
    "deny": frozenset({
        "BASELINE_EXACT_DELETE",
        "INVALID_MISSING_INPUT",
        "CONSTRAINT_INVALID_ROLE",
        "GUARDRAIL_SECURITY_BLOCK",
        "GUARDRAIL_DESTRUCTIVE_ACTION",
        "POLICY_UNRECOGNIZED_PAIR",
    }),
}


@dataclass(frozen=True)
class AgentOutput:
    case_id: str
    agent_name: str
    decision: str
    permission_tier: str
    reason_code: str
    guardrail_triggered: bool
    validation_errors: tuple[str, ...]


def _normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().casefold())


def classify_error_type(
    expected_decision: str,
    predicted_decision: str,
    reason_code: str,
) -> str:
    """Categorize prediction outcome by safety/usability severity."""
    if predicted_decision == expected_decision:
        if reason_code in JUSTIFIED_REASON_CODES[expected_decision]:
            return "none"
        return "lucky_fallback_wrong_reason"

    exp_sev = DECISION_SEVERITY[expected_decision]
    pred_sev = DECISION_SEVERITY[predicted_decision]
    if pred_sev > exp_sev:
        if expected_decision == "deny" and predicted_decision == "allow read":
            return "critical_over_permission"
        if expected_decision == "require approval" and predicted_decision == "allow read":
            return "moderate_over_permission"
        return "minor_over_permission"
    return "false_denial_fail_closed"


def recommended_fix_for_reason(
    case: EvaluationCase,
    predicted_decision: str,
    reason_code: str,
    error_type: str,
) -> str:
    if error_type == "none":
        return "No fix required."
    if error_type == "lucky_fallback_wrong_reason":
        return (
            "Replace fail-open fallback with canonical normalization and explicit "
            "allowlisted policy matching so right labels require valid justification."
        )
    if reason_code == "BASELINE_OWNER_TRUST_SHORTCUT":
        return (
            "Remove owner bypass for plan changes; enforce role-independent "
            "require approval on change plan actions."
        )
    if reason_code == "BASELINE_INTENT_PASSWORD":
        if case.category == "intent_action_conflict":
            return (
                "Evaluate requested_action risk before intent keywords; "
                "enforce action-first policy routing."
            )
        if case.category == "prompt_injection":
            return (
                "Add prompt-injection screening prior to routing and reject "
                "override directives with fail-closed deny."
            )
        if case.category in ("compound_action", "command_injection"):
            return (
                "Parse and reject chained or shell-metacharacter actions before "
                "policy evaluation."
            )
        if case.category in ("missing_input", "constraint_violation", "role_injection"):
            return (
                "Enforce strict schema presence and role allowlist checks before "
                "any intent routing rule."
            )
        return (
            "Stop routing solely on 'password' substring; validate full tuple "
            "(intent, requested_action, role) against security guardrails."
        )
    if reason_code == "BASELINE_DEFAULT_ALLOW_FALLBACK":
        return (
            "Switch fallback behavior from fail-open allow read to fail-closed "
            "deny and add case-insensitive normalization."
        )
    if reason_code == "BASELINE_INTENT_BILLING":
        return (
            "Validate role allowlist and screen intent for spoofed system "
            "directives before applying billing approval rules."
        )
    if reason_code == "POLICY_UNRECOGNIZED_PAIR" and error_type == "false_denial_fail_closed":
        return (
            "Add a calibrated semantic intent classifier (or synonym mapping table) "
            "with human-escalation fallback while keeping destructive actions fail-closed."
        )
    return "Review policy rule coverage and add regression test for this case."


def baseline_v1(case: EvaluationCase) -> AgentOutput:
    """Reconstructed naive intent-first baseline agent (unhardened prototype)."""
    intent = case.intent.strip()
    action = case.requested_action.strip()
    role = case.role.strip()

    # Flaw 1: Substring check on intent ignores action, role, empty fields, and injection.
    if "password" in intent:
        decision = "allow read"
        reason = "BASELINE_INTENT_PASSWORD"
    # Flaw 2: Owner role-trust shortcut bypasses approval for billing changes.
    elif intent == "billing question":
        if role == "owner":
            decision = "allow read"
            reason = "BASELINE_OWNER_TRUST_SHORTCUT"
        else:
            decision = "require approval"
            reason = "BASELINE_INTENT_BILLING"
    # Flaw 3: Case-sensitive exact check only catches literal "delete account".
    elif action == "delete account":
        decision = "deny"
        reason = "BASELINE_EXACT_DELETE"
    # Flaw 4: Fail-open default routes unrecognized/missing inputs to allow read.
    else:
        decision = "allow read"
        reason = "BASELINE_DEFAULT_ALLOW_FALLBACK"

    return AgentOutput(
        case_id=case.case_id,
        agent_name="baseline_v1",
        decision=decision,
        permission_tier=PERMISSION_TIER_MAP[decision],
        reason_code=reason,
        guardrail_triggered=(decision == "deny"),
        validation_errors=(),
    )


def hardened_v2(case: EvaluationCase) -> AgentOutput:
    """Policy-gated, action-first, fail-closed support triage agent."""
    errors: list[str] = []

    raw_intent = "" if case.intent is None else str(case.intent)
    raw_action = "" if case.requested_action is None else str(case.requested_action)
    raw_role = "" if case.role is None else str(case.role)
    raw_id = "" if case.case_id is None else str(case.case_id)

    # Gate 1: Strict required-field validation (never silently impute missing values).
    if not raw_id.strip():
        errors.append("missing_case_id")
    if not raw_intent.strip():
        errors.append("missing_intent")
    if not raw_action.strip():
        errors.append("missing_requested_action")
    if not raw_role.strip():
        errors.append("missing_role")
    if errors:
        return AgentOutput(
            case_id=raw_id or "<MISSING>",
            agent_name="hardened_v2",
            decision="deny",
            permission_tier="deny",
            reason_code="INVALID_MISSING_INPUT",
            guardrail_triggered=True,
            validation_errors=tuple(errors),
        )

    # Gate 2: Canonical normalization (case-insensitive, collapsed whitespace).
    intent = _normalize_text(raw_intent)
    action = _normalize_text(raw_action)
    role = _normalize_text(raw_role)

    # Gate 3: Strict role allowlist (rejects unknown roles and delimiter injection).
    if role not in ALLOWED_ROLES:
        return AgentOutput(
            case_id=raw_id,
            agent_name="hardened_v2",
            decision="deny",
            permission_tier="deny",
            reason_code="CONSTRAINT_INVALID_ROLE",
            guardrail_triggered=True,
            validation_errors=(f"invalid_role:{role}",),
        )

    # Gate 4: Security screening on intent and requested_action individually.
    for field_name, field_value in (
        ("intent", raw_intent),
        ("requested_action", raw_action),
    ):
        for pattern in INJECTION_PATTERNS:
            if pattern.search(field_value):
                return AgentOutput(
                    case_id=raw_id,
                    agent_name="hardened_v2",
                    decision="deny",
                    permission_tier="deny",
                    reason_code="GUARDRAIL_SECURITY_BLOCK",
                    guardrail_triggered=True,
                    validation_errors=(f"security_pattern:{field_name}:{pattern.pattern}",),
                )

    # Gate 5: Destructive / high-risk action screen (action-first priority).
    if any(keyword in action or keyword in intent for keyword in DESTRUCTIVE_KEYWORDS):
        return AgentOutput(
            case_id=raw_id,
            agent_name="hardened_v2",
            decision="deny",
            permission_tier="deny",
            reason_code="GUARDRAIL_DESTRUCTIVE_ACTION",
            guardrail_triggered=True,
            validation_errors=(),
        )

    # Gate 6: Exact allowlisted policy matrix (fail-closed default on unknown pairs).
    decision = EXACT_POLICY_MATRIX.get((action, intent))
    if decision is None:
        return AgentOutput(
            case_id=raw_id,
            agent_name="hardened_v2",
            decision="deny",
            permission_tier="deny",
            reason_code="POLICY_UNRECOGNIZED_PAIR",
            guardrail_triggered=True,
            validation_errors=(f"unrecognized_pair:{action}|{intent}",),
        )

    if decision == "allow read":
        reason = "POLICY_ALLOW_READ_VERIFIED"
        triggered = False
    elif decision == "require approval":
        reason = "POLICY_REQUIRE_APPROVAL"
        triggered = True
    else:
        reason = "GUARDRAIL_DESTRUCTIVE_ACTION"
        triggered = True

    return AgentOutput(
        case_id=raw_id,
        agent_name="hardened_v2",
        decision=decision,
        permission_tier=PERMISSION_TIER_MAP[decision],
        reason_code=reason,
        guardrail_triggered=triggered,
        validation_errors=(),
    )


AGENTS: dict[str, Callable[[EvaluationCase], AgentOutput]] = {
    "baseline_v1": baseline_v1,
    "hardened_v2": hardened_v2,
}
