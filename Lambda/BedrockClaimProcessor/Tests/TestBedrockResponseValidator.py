"""
ZeroTrust-Compliant-PHI-HealthCloud
Unit Tests — Bedrock Response Validator

Tests that the validator correctly identifies valid responses,
malformed JSON, missing fields, and PII leakage.
No Bedrock calls needed.
"""

import sys
import os
import json
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from BedrockResponseValidator import ValidateResponse


class TestBedrockResponseValidator(unittest.TestCase):

    def _ValidResponse(self):
        return json.dumps({
            "ClaimId": "CLM-001",
            "OverallRisk": "LOW",
            "DenialProbability": 15,
            "MissingFields": [],
            "ValidationErrors": [],
            "RiskFactors": ["Standard office visit"],
            "Summary": "Claim appears complete with low denial risk."
        })

    def test_ValidResponsePasses(self):
        Result = ValidateResponse(self._ValidResponse())
        self.assertTrue(Result["IsValid"])
        self.assertFalse(Result["PiiLeakDetected"])

    def test_InvalidJsonFails(self):
        Result = ValidateResponse("not valid json at all")
        self.assertFalse(Result["IsValid"])

    def test_MissingFieldsFlagged(self):
        Partial = json.dumps({"ClaimId": "CLM-001", "OverallRisk": "LOW"})
        Result = ValidateResponse(Partial)
        self.assertFalse(Result["IsValid"])

    def test_PiiLeakDetected(self):
        WithSsn = json.dumps({
            "ClaimId": "CLM-001",
            "OverallRisk": "HIGH",
            "DenialProbability": 90,
            "MissingFields": [],
            "ValidationErrors": [],
            "RiskFactors": [],
            "Summary": "Patient SSN is 123-45-6789 and should be reviewed."
        })
        Result = ValidateResponse(WithSsn)
        self.assertTrue(Result["PiiLeakDetected"])

    def test_InvalidRiskLevelWarned(self):
        BadRisk = json.dumps({
            "ClaimId": "CLM-001",
            "OverallRisk": "SUPER_HIGH",
            "DenialProbability": 50,
            "MissingFields": [],
            "ValidationErrors": [],
            "RiskFactors": [],
            "Summary": "Test"
        })
        Result = ValidateResponse(BadRisk)
        self.assertTrue(any("Invalid OverallRisk" in W for W in Result["Warnings"]))

    def test_DenialProbabilityOutOfRange(self):
        BadProb = json.dumps({
            "ClaimId": "CLM-001",
            "OverallRisk": "HIGH",
            "DenialProbability": 150,
            "MissingFields": [],
            "ValidationErrors": [],
            "RiskFactors": [],
            "Summary": "Test"
        })
        Result = ValidateResponse(BadProb)
        self.assertTrue(any("out of range" in W for W in Result["Warnings"]))

    def test_MarkdownCodeFencesStripped(self):
        Fenced = '```json\n' + self._ValidResponse() + '\n```'
        Result = ValidateResponse(Fenced)
        self.assertTrue(Result["IsValid"])


if __name__ == "__main__":
    unittest.main()
