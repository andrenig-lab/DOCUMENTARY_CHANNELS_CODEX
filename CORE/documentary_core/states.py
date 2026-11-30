"""Explicit state machines. No implicit approval or silent state promotion."""

from __future__ import annotations


class InvalidTransition(ValueError):
    pass


TRANSITIONS: dict[str, dict[str, set[str]]] = {
    "episode": {
        "IDEA": {"PITCH_APPROVED", "CANCELLED"},
        "PITCH_APPROVED": {"RESEARCH_IN_PROGRESS", "CANCELLED"},
        "RESEARCH_IN_PROGRESS": {"RESEARCH_LOCKED", "PITCH_APPROVED"},
        "RESEARCH_LOCKED": {"OUTLINE_APPROVED", "RESEARCH_IN_PROGRESS"},
        "OUTLINE_APPROVED": {"SCRIPT_DRAFT", "RESEARCH_LOCKED"},
        "SCRIPT_DRAFT": {"SCRIPT_APPROVED", "OUTLINE_APPROVED"},
        "SCRIPT_APPROVED": {"NARRATION_READY", "SCRIPT_DRAFT"},
        "NARRATION_READY": {"AUDIO_LOCKED", "SCRIPT_APPROVED"},
        "AUDIO_LOCKED": {"SEGMENTED"},
        "SEGMENTED": {"EDITORIAL_PACKAGE_APPROVED"},
        "EDITORIAL_PACKAGE_APPROVED": {"HANDED_TO_PHASE_B"},
        "HANDED_TO_PHASE_B": {"VISUAL_PLANNING"},
        "VISUAL_PLANNING": {"VISUAL_PACKAGE_APPROVED"},
        "VISUAL_PACKAGE_APPROVED": {"HANDED_TO_PHASE_C"},
        "HANDED_TO_PHASE_C": {"TECHNICAL_EXECUTION"},
        "TECHNICAL_EXECUTION": {"RENDERED", "TECHNICAL_BLOCKED"},
        "TECHNICAL_BLOCKED": {"TECHNICAL_EXECUTION"},
        "RENDERED": {"QC_IN_PROGRESS"},
        "QC_IN_PROGRESS": {"QC_PASSED", "QC_FAILED"},
        "QC_FAILED": {"TECHNICAL_EXECUTION", "VISUAL_PLANNING", "SCRIPT_DRAFT"},
        "QC_PASSED": {"DELIVERED"},
        "DELIVERED": set(),
        "CANCELLED": set(),
    },
    "asset": {
        "DISCOVERED": {"RESEARCHED", "REJECTED"},
        "RESEARCHED": {"PENDING_REVIEW", "REJECTED"},
        "PENDING_REVIEW": {"APPROVED", "REJECTED"},
        "APPROVED": {"SUPERSEDED"},
        "REJECTED": {"RESEARCHED"},
        "SUPERSEDED": set(),
    },
    "execution": {
        "PENDING": {"RUNNING", "CANCELLED"},
        "RUNNING": {"SUCCEEDED", "FAILED", "BLOCKED"},
        "BLOCKED": {"PENDING"},
        "FAILED": {"PENDING"},
        "SUCCEEDED": set(),
        "CANCELLED": set(),
    },
    "editorial_query": {
        "OPEN": {"ANSWERED", "CANCELLED"},
        "ANSWERED": {"CLOSED", "OPEN"},
        "CLOSED": set(),
        "CANCELLED": set(),
    },
}


def transition(domain: str, current: str, target: str) -> str:
    """Return target only when the declared transition is legal."""
    domain_rules = TRANSITIONS.get(domain)
    if domain_rules is None:
        raise InvalidTransition(f"Unknown state domain: {domain}")
    allowed = domain_rules.get(current)
    if allowed is None or target not in allowed:
        raise InvalidTransition(
            f"Transition not allowed for {domain}: {current} -> {target}"
        )
    return target