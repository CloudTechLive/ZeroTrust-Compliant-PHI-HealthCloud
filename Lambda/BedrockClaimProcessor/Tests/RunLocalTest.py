"""
ZeroTrust-Compliant-PHI-HealthCloud
Local Test Runner — test claim processing from your machine

Usage:
    python Lambda/BedrockClaimProcessor/Tests/RunLocalTest.py
    python Lambda/BedrockClaimProcessor/Tests/RunLocalTest.py --all
    python Lambda/BedrockClaimProcessor/Tests/RunLocalTest.py --file SampleClaimMissingDiagnosisCode.json

Requires:
    - AWS SSO login (make sso-login)
    - AWS_PROFILE set to a profile with Bedrock access
    - Bedrock model access enabled in your AWS account
"""

import sys
import os
import json
import glob
import argparse

# Add parent directory to path so we can import the Lambda modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from Handler import Handler


def RunSingleTest(FixtureFile):
    """Run a single claim through the processor and print results."""
    FileName = os.path.basename(FixtureFile)

    print(f"\n{'='*70}")
    print(f"  PROCESSING: {FileName}")
    print(f"{'='*70}")

    with open(FixtureFile, "r") as F:
        ClaimData = json.load(F)

    print(f"  Claim ID:     {ClaimData.get('ClaimId', 'N/A')}")
    print(f"  Patient:      {ClaimData.get('Patient', {}).get('LastName', 'N/A')}, {ClaimData.get('Patient', {}).get('FirstName', 'N/A')}")
    print(f"  Procedures:   {len(ClaimData.get('Procedures', []))}")
    print(f"  Total charge: ${ClaimData.get('TotalChargeAmount', 0):,.2f}")
    print(f"  Sending to Bedrock...")
    print()

    # Call the handler as Lambda would
    Response = Handler(ClaimData, None)
    StatusCode = Response["statusCode"]
    Body = json.loads(Response["body"])

    if StatusCode == 200:
        print(f"  RESULT: {Body.get('OverallRisk', 'N/A')} risk")
        print(f"  Denial probability: {Body.get('DenialProbability', 'N/A')}%")
        print()

        # Missing fields
        MissingFields = Body.get("MissingFields", [])
        if MissingFields:
            print(f"  MISSING FIELDS ({len(MissingFields)}):")
            for Field in MissingFields:
                print(f"    [{Field.get('Severity', '?')}] {Field.get('Field', '?')}")
                print(f"         Fix: {Field.get('Recommendation', 'N/A')}")
        else:
            print(f"  MISSING FIELDS: None")

        print()

        # Validation errors
        ValidationErrors = Body.get("ValidationErrors", [])
        if ValidationErrors:
            print(f"  VALIDATION ERRORS ({len(ValidationErrors)}):")
            for Error in ValidationErrors:
                print(f"    [{Error.get('Severity', '?')}] {Error.get('Issue', '?')}")
                print(f"         Field: {Error.get('AffectedField', 'N/A')}")
                print(f"         Fix:   {Error.get('Recommendation', 'N/A')}")
        else:
            print(f"  VALIDATION ERRORS: None")

        print()

        # Risk factors
        RiskFactors = Body.get("RiskFactors", [])
        if RiskFactors:
            print(f"  RISK FACTORS:")
            for Factor in RiskFactors:
                print(f"    - {Factor}")

        print()
        print(f"  SUMMARY: {Body.get('Summary', 'N/A')}")

        # Processing metadata
        Meta = Body.get("ProcessingMetadata", {})
        print()
        print(f"  --- Processing metadata ---")
        print(f"  Latency:    {Meta.get('LatencyMs', 'N/A')}ms")
        print(f"  Model:      {Meta.get('ModelId', 'N/A')}")
        print(f"  Injection:  {'YES - DETECTED' if Meta.get('InjectionDetected') else 'None'}")
        if Meta.get("InputWarnings"):
            print(f"  Warnings:   {', '.join(Meta['InputWarnings'])}")

    else:
        print(f"  ERROR (HTTP {StatusCode}):")
        print(f"  {json.dumps(Body, indent=2)}")

    print(f"\n{'='*70}\n")
    return StatusCode


def main():
    Parser = argparse.ArgumentParser(description="Test claim processor locally")
    Parser.add_argument("--all", action="store_true", help="Run all fixture files")
    Parser.add_argument("--file", type=str, help="Run a specific fixture file")
    Args = Parser.parse_args()

    FixtureDir = os.path.join(os.path.dirname(__file__), "Fixtures")

    if Args.file:
        FilePath = os.path.join(FixtureDir, Args.file)
        if not os.path.exists(FilePath):
            print(f"File not found: {FilePath}")
            sys.exit(1)
        RunSingleTest(FilePath)

    elif Args.all:
        Files = sorted(glob.glob(os.path.join(FixtureDir, "*.json")))
        print(f"\nRunning {len(Files)} test claims through Bedrock...\n")
        Results = {}
        for File in Files:
            Status = RunSingleTest(File)
            Results[os.path.basename(File)] = Status

        print(f"\n{'='*70}")
        print(f"  TEST SUMMARY")
        print(f"{'='*70}")
        for Name, Status in Results.items():
            Emoji = "PASS" if Status == 200 else "FAIL"
            print(f"  [{Emoji}] {Name}")
        print(f"{'='*70}\n")

    else:
        # Default: run the complete claim as a quick smoke test
        DefaultFile = os.path.join(FixtureDir, "SampleClaimAllFieldsPresent.json")
        if os.path.exists(DefaultFile):
            RunSingleTest(DefaultFile)
        else:
            print("No fixture files found. Use --file or --all")


if __name__ == "__main__":
    main()
