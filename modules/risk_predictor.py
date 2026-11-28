import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

def predict_risk(code_diff_or_change: str, existing_tests: str) -> str:
    """
    Analyzes code changes/commits and predicts high-risk areas
    and which test cases must be prioritized using the modern Google GenAI SDK.
    """
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    
    prompt = f"""
    You are an AI QA Risk Predictor. Analyze the following recent code change/commit summary 
    against our existing test suite.

    Recent Code Changes:
    {code_diff_or_change}

    Existing Test Suite / Requirements:
    {existing_tests}

    Provide a structured output with:
    1. Risk Level (High / Medium / Low) with a percentage score.
    2. Vulnerable Modules likely impacted by this change.
    3. Prioritized Test Cases to run immediately (Predictive Test Selection).
    4. Suggested New Edge-Case Tests to add.
    """
    
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
    )
    return response.text