import os
import google.generativeai as genai
from typing import Dict, Optional
from dotenv import load_dotenv

load_dotenv()

class LLMHandler:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-2.0-flash')
        else:
            print("Warning: GEMINI_API_KEY not found. LLM explanations will be disabled.")
            self.model = None

    def generate_report_text(self, context: Dict) -> Dict:
        """
        Generates text explanations based on analysis context using Gemini.
        """
        if not self.model:
            return {
                "plain_language": "LLM Generation Disabled (Missing API Key).",
                "legal_summary": "LLM Generation Disabled."
            }

        score = context.get("score", 0)
        classification = context.get("classification", "Unknown")
        anomalies = context.get("anomalies", [])
        
        prompt = f"""
        You are a strict, forensic media analyst. 
        Analyze the following data and generate a professional, objective report summary.
        
        DATA:
        - Credibility Score: {score}/100 (Where 100 is perfectly authentic, 0 is definitely fake)
        - Classification: {classification}
        - Detected Anomalies: {', '.join(anomalies) if anomalies else 'None'}
        
        OUTPUT REQUIREMENTS:
        1. "plain_language": A 2-sentence summary for a general user explaining why it is or isn't suspicious.
        2. "legal_summary": A specific, technical paragraph citing the evidence suitable for a chain-of-custody report.
        
        Return the response in strictly valid JSON format with keys "plain_language" and "legal_summary". 
        Do not use markdown formatting like ```json.
        """
        
        try:
            response = self.model.generate_content(prompt)
            # Simple cleaning if model includes markdown
            text = response.text.replace("```json", "").replace("```", "").strip()
            
            # Safe JSON parsing
            import json
            try:
                data = json.loads(text)
                return data
            except json.JSONDecodeError:
                # Fallback if model just returns text
                return {
                    "plain_language": text[:200] + "...",
                    "legal_summary": text
                }
        except Exception as e:
            print(f"LLM Error: {e}")
            error_str = str(e)
            if "429" in error_str or "quota" in error_str.lower():
                return {
                    "plain_language": "AI analysis is currently unavailable due to high traffic (Quota Exceeded). However, the forensic scores above are accurate.",
                    "legal_summary": "Automated narrative generation was skipped due to API rate limits. Refer to the statistical breakdown for details."
                }
            return {
                "plain_language": "Analysis complete. Detailed AI explanation unavailable at this time.",
                "legal_summary": "Analysis completed, explanation unavailable."
            }

llm_handler = LLMHandler()
