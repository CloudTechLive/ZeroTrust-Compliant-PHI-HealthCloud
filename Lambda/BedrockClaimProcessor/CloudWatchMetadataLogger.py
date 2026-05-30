"""
ZeroTrust-Compliant-PHI-HealthCloud
CloudWatch Metadata Logger

Logs claim processing metadata to CloudWatch without ever
including raw PHI. Only claim IDs, scores, latency, and
model metadata are logged.
"""

import json
import time
import logging

Logger = logging.getLogger("ClaimProcessor")
Logger.setLevel(logging.INFO)


def LogClaimProcessed(ClaimId, DenialProbability, OverallRisk,
                      MissingFieldCount, ValidationErrorCount,
                      LatencyMs, ModelId, InjectionDetected=False):
    """
    Logs a structured metadata record for a processed claim.
    NO raw claim text, NO patient data, NO PHI of any kind.
    """
    LogEntry = {
        "EventType": "ClaimProcessed",
        "Timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "ClaimId": ClaimId,
        "DenialProbability": DenialProbability,
        "OverallRisk": OverallRisk,
        "MissingFieldCount": MissingFieldCount,
        "ValidationErrorCount": ValidationErrorCount,
        "InjectionDetected": InjectionDetected,
        "LatencyMs": round(LatencyMs, 2),
        "ModelId": ModelId,
    }

    Logger.info(json.dumps(LogEntry))
    return LogEntry


def LogClaimRejected(ClaimId, Reason, InjectionDetected=False):
    """
    Logs when a claim is rejected before reaching Bedrock.
    """
    LogEntry = {
        "EventType": "ClaimRejected",
        "Timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "ClaimId": ClaimId,
        "RejectionReason": Reason,
        "InjectionDetected": InjectionDetected,
    }

    Logger.info(json.dumps(LogEntry))
    return LogEntry
