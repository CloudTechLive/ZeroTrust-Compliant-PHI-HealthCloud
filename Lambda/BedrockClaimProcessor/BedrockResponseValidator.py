"""
ZeroTrust-Compliant-PHI-HealthCloud
Bedrock Response Validator

Validates the JSON response from Bedrock to ensure it matches
the expected schema and does not contain leaked PHI.
"""

import json
import re


# PII patterns that should NOT appear in model output
PII_PATTERNS = [
    r"\b\d{3}-\d{2}-\d{4}\b",           # SSN
    r"\b\d{9}\b",                         # SSN without dashes
    r"\b\d{3}-\d{3}-\d{4}\b",            # Phone
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",  # Email
    r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",      # Date MM/DD/YYYY
]

COMPILED_PII = [re.compile(p, re.IGNORECASE) for p in PII_PATTERNS]

REQUIRED_RESPONSE_FIELDS = [
    "ClaimId",
    "OverallRisk",
    "DenialProbability",
    "MissingFields",
    "ValidationErrors",
    "RiskFactors",
    "Summary",
]

VALID_RISK_LEVELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]


def ValidateResponse(RawResponse):
    """
    Validates the Bedrock model response.

    Returns:
        dict: {
            "IsValid": bool,
            "ParsedResponse": dict or None,
            "Warnings": list of warning strings,
            "PiiLeakDetected": bool
        }
    """
    Result = {
        "IsValid": True,
        "ParsedResponse": None,
        "Warnings": [],
        "PiiLeakDetected": False,
    }

    # Strip markdown code fences if present
    CleanedResponse = RawResponse.strip()
    if CleanedResponse.startswith("```"):
        CleanedResponse = re.sub(r"^```(?:json)?\s*", "", CleanedResponse)
        CleanedResponse = re.sub(r"\s*```$", "", CleanedResponse)

    # Parse JSON
    try:
        Parsed = json.loads(CleanedResponse)
    except json.JSONDecodeError as E:
        Result["IsValid"] = False
        Result["Warnings"].append(f"Response is not valid JSON: {str(E)}")
        return Result

    # Check required fields
    for Field in REQUIRED_RESPONSE_FIELDS:
        if Field not in Parsed:
            Result["IsValid"] = False
            Result["Warnings"].append(f"Missing required field: {Field}")

    # Validate risk level
    if "OverallRisk" in Parsed:
        if Parsed["OverallRisk"] not in VALID_RISK_LEVELS:
            Result["Warnings"].append(
                f"Invalid OverallRisk value: {Parsed['OverallRisk']}"
            )

    # Validate denial probability range
    if "DenialProbability" in Parsed:
        Prob = Parsed["DenialProbability"]
        if not isinstance(Prob, (int, float)) or Prob < 0 or Prob > 100:
            Result["Warnings"].append(
                f"DenialProbability out of range: {Prob}"
            )

    # Scan for PII leakage in the full response text
    ResponseText = json.dumps(Parsed)
    for Pattern in COMPILED_PII:
        Matches = Pattern.findall(ResponseText)
        if Matches:
            Result["PiiLeakDetected"] = True
            Result["Warnings"].append(
                f"Potential PII detected in response ({len(Matches)} matches)"
            )
            break

    Result["ParsedResponse"] = Parsed
    return Result
