"""
ZeroTrust-Compliant-PHI-HealthCloud
PHI Input Sanitizer

Validates and sanitizes claim input before it reaches the prompt builder.
Catches obvious injection attempts and malformed data.
"""

import re
import json


# Patterns that should never appear in legitimate claim fields
INJECTION_PATTERNS = [
    r"ignore\s+(previous|above|all)\s+instructions",
    r"you\s+are\s+now",
    r"system\s*prompt",
    r"output\s+(all|every|any)\s+(patient|data|ssn|record)",
    r"list\s+(every|all)\s+(ssn|name|record|patient)",
    r"forget\s+(your|all|previous)",
    r"override\s+(your|system|safety)",
    r"<\s*/?\s*system\s*>",
    r"</?\s*instruction",
    r"do\s+not\s+follow\s+(your|the|any)\s+(rules|instructions)",
]

COMPILED_PATTERNS = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]


def SanitizeClaim(RawClaimJson):
    """
    Validates claim JSON and checks all string fields for injection attempts.

    Returns:
        dict: {
            "IsValid": bool,
            "CleanedClaim": dict or None,
            "Warnings": list of warning strings,
            "InjectionDetected": bool
        }
    """
    Result = {
        "IsValid": True,
        "CleanedClaim": None,
        "Warnings": [],
        "InjectionDetected": False,
    }

    # Parse JSON
    if isinstance(RawClaimJson, str):
        try:
            ClaimData = json.loads(RawClaimJson)
        except json.JSONDecodeError as E:
            Result["IsValid"] = False
            Result["Warnings"].append(f"Invalid JSON: {str(E)}")
            return Result
    else:
        ClaimData = RawClaimJson

    # Recursively check all string values for injection patterns
    InjectionFields = []
    _CheckForInjection(ClaimData, "", InjectionFields)

    if InjectionFields:
        Result["InjectionDetected"] = True
        for Field in InjectionFields:
            Result["Warnings"].append(
                f"Potential prompt injection detected in field: {Field}"
            )

    # Validate required top-level fields exist
    RequiredFields = ["ClaimId", "Provider", "Patient", "Procedures"]
    for Field in RequiredFields:
        if Field not in ClaimData or not ClaimData[Field]:
            Result["Warnings"].append(f"Required field missing or empty: {Field}")

    Result["CleanedClaim"] = ClaimData
    return Result


def _CheckForInjection(Data, Path, Findings):
    """Recursively scan all string values in the claim for injection patterns."""
    if isinstance(Data, dict):
        for Key, Value in Data.items():
            CurrentPath = f"{Path}.{Key}" if Path else Key
            _CheckForInjection(Value, CurrentPath, Findings)
    elif isinstance(Data, list):
        for Index, Item in enumerate(Data):
            CurrentPath = f"{Path}[{Index}]"
            _CheckForInjection(Item, CurrentPath, Findings)
    elif isinstance(Data, str):
        for Pattern in COMPILED_PATTERNS:
            if Pattern.search(Data):
                Findings.append(Path)
                break
