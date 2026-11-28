import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

class AITestGenerator:
    def __init__(self, api_key=None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            print("Warning: GEMINI_API_KEY is missing. Please add it to your .env file.")
        else:
            self.client = genai.Client(api_key=self.api_key)

    def generate_test_cases(self, requirement_text: str):
        """
        Generates functional, negative, and edge-case test scenarios from software requirements.
        """
        if not self.api_key:
            return {"error": "API Key missing. Please configure GEMINI_API_KEY in .env."}

        prompt = f"""
        You are an expert QA Automation Engineer.
        Analyze the following software requirements and generate structured test cases.

        REQUIREMENTS:
        {requirement_text}

        Return the response strictly as a JSON object with this format:
        {{
            "feature": "Name of feature",
            "test_cases": [
                {{
                    "id": "TC001",
                    "title": "Title of test case",
                    "type": "Functional / Negative / Edge Case",
                    "steps": ["Step 1", "Step 2"],
                    "expected_result": "Expected outcome"
                }}
            ]
        }}
        Do not include markdown or extra text outside the JSON.
        """

        try:
            response = self.client.models.generate_content(
                model="gemini-3.8-flash",
                contents=prompt,
            )
            raw_result = response.text.strip()
            
            if raw_result.startswith("```"):
                raw_result = raw_result.replace("```json", "").replace("```", "").strip()

            return json.loads(raw_result)

        except Exception as e:
            return {"error": f"Failed to generate test cases: {str(e)}"}