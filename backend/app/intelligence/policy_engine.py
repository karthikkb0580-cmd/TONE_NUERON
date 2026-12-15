from backend.app.schemas.communication import (
    Channel,
    RiskAssessment,
)

from backend.app.intelligence.risk_engine import (
    load_policy,
)


def evaluate_policy(
    channel: Channel,
    risk: RiskAssessment,
    simulate_gate: bool = False,
) -> dict:

    config = load_policy()

    if risk.level == "unknown":

        action = "unavailable"

    else:

        action = config["channels"][channel][risk.level]

    if action == "hold" and not simulate_gate:

        action = "suggest"

    expression = config["mascot"][action]

    if action == "suggest" and risk.level == "high":

        expression = "worried"

    messages = {
        "allow": (
            "No clear communication issue was detected."
        ),
        "suggest": (
            "This message may benefit from a communication review."
        ),
        "hold": (
            "Simulated Send hold. Review the message before sending."
        ),
        "unavailable": (
            "Communication analysis is currently unavailable."
        ),
    }

    return {
        "action": action,
        "mascot_expression": expression,
        "explanation": messages[action],
    }