"""
ZeroTrust-Compliant-PHI-HealthCloud
Lambda Handler — Bedrock Claim Processor

Entry point for the Lambda function. Processes healthcare claims
through AWS Bedrock (Claude) to predict denial risk.

This handler:
1. Receives a claim JSON event
2. Sanitizes input for injection attempts
3. Builds a fixed system prompt + structured user prompt
4. Calls Bedrock via VPC endpoint (no internet)
5. Validates the response schema and checks for PII leakage
6. Logs metadata only (never raw PHI) to CloudWatch
7. Returns the structured denial risk assessment
"""

import json
import time
import boto3

from BedrockPromptBuilder import BuildSystemPrompt, BuildUserPrompt
from PhiInputSanitizer import SanitizeClaim
from BedrockResponseValidator import ValidateResponse
from CloudWatchMetadataLogger import LogClaimProcessed, LogClaimRejected

# Bedrock client — uses VPC endpoint in production, direct in local testing
BedrockClient = boto3.client("bedrock-runtime", region_name="us-east-1")

# Model configuration
MODEL_ID = "us.anthropic.claude-sonnet-4-5-20250929-v1:0"
MAX_TOKENS = 2048


def Handler(Event, Context):
    """
    Lambda entry point.

    Event: raw claim JSON (dict or JSON string)
    Returns: structured denial risk assessment
    """
    StartTime = time.time()
    ClaimId = "UNKNOWN"

    try:
        # Step 1: Extract claim data
        if isinstance(Event, str):
            ClaimData = json.loads(Event)
        elif "body" in Event:
            ClaimData = json.loads(Event["body"]) if isinstance(Event["body"], str) else Event["body"]
        else:
            ClaimData = Event

        ClaimId = ClaimData.get("ClaimId", "UNKNOWN")

        # Step 2: Sanitize input
        SanitizeResult = SanitizeClaim(ClaimData)

        if not SanitizeResult["IsValid"]:
            LogClaimRejected(ClaimId, "Invalid input: " + "; ".join(SanitizeResult["Warnings"]))
            return _BuildResponse(400, {
                "Error": "Invalid claim data",
                "Details": SanitizeResult["Warnings"],
            })

        # Step 3: Build prompts
        SystemPrompt = BuildSystemPrompt()
        ClaimJson = json.dumps(SanitizeResult["CleanedClaim"], indent=2)
        UserPrompt = BuildUserPrompt(ClaimJson)

        # Step 4: Call Bedrock
        BedrockResponse = BedrockClient.invoke_model(
            modelId=MODEL_ID,
            contentType="application/json",
            accept="application/json",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "system": SystemPrompt,
                "messages": [
                    {"role": "user", "content": UserPrompt}
                ],
                "max_tokens": MAX_TOKENS,
                "temperature": 0.1,
            }),
        )

        # Step 5: Parse Bedrock response
        ResponseBody = json.loads(BedrockResponse["body"].read())
        ModelOutput = ResponseBody["content"][0]["text"]

        # Step 6: Validate response
        ValidationResult = ValidateResponse(ModelOutput)

        if ValidationResult["PiiLeakDetected"]:
            LogClaimRejected(ClaimId, "PII leak detected in model response")
            return _BuildResponse(500, {
                "Error": "Response validation failed — potential PII leak blocked",
                "ClaimId": ClaimId,
            })

        if not ValidationResult["IsValid"]:
            LogClaimRejected(ClaimId, "Invalid response schema: " + "; ".join(ValidationResult["Warnings"]))
            return _BuildResponse(500, {
                "Error": "Response validation failed",
                "Details": ValidationResult["Warnings"],
            })

        ParsedResult = ValidationResult["ParsedResponse"]

        # Step 7: Log metadata (never PHI)
        LatencyMs = (time.time() - StartTime) * 1000
        LogClaimProcessed(
            ClaimId=ClaimId,
            DenialProbability=ParsedResult.get("DenialProbability", -1),
            OverallRisk=ParsedResult.get("OverallRisk", "UNKNOWN"),
            MissingFieldCount=len(ParsedResult.get("MissingFields", [])),
            ValidationErrorCount=len(ParsedResult.get("ValidationErrors", [])),
            LatencyMs=LatencyMs,
            ModelId=MODEL_ID,
            InjectionDetected=SanitizeResult["InjectionDetected"],
        )

        # Add processing metadata to response
        ParsedResult["ProcessingMetadata"] = {
            "LatencyMs": round(LatencyMs, 2),
            "ModelId": MODEL_ID,
            "InjectionDetected": SanitizeResult["InjectionDetected"],
            "InputWarnings": SanitizeResult["Warnings"],
        }

        return _BuildResponse(200, ParsedResult)

    except Exception as E:
        LatencyMs = (time.time() - StartTime) * 1000
        LogClaimRejected(ClaimId, f"Unhandled error: {str(E)}")
        return _BuildResponse(500, {
            "Error": "Internal processing error",
            "ClaimId": ClaimId,
        })


def _BuildResponse(StatusCode, Body):
    """Build a standard API Gateway-compatible response."""
    return {
        "statusCode": StatusCode,
        "headers": {
            "Content-Type": "application/json",
            "X-Content-Type-Options": "nosniff",
        },
        "body": json.dumps(Body, indent=2),
    }
