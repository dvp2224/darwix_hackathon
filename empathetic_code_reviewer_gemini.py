"""
empathetic_code_reviewer_gemini.py

A version of the Empathetic Code Reviewer that supports Google Gemini API.
Allows user to choose between OpenAI and Gemini by specifying the key type.
"""
import json
import os
from typing import Dict, Any, Optional
from empathetic_enhancements import (
    analyze_severity, get_severity_badge, get_resource_links, format_resource_links,
    generate_holistic_summary, aggregate_resource_links, generate_code_diff, plain_english_summary
)

class GeminiClient:
    """Wrapper for Gemini API (Google AI Studio/Vertex AI)."""
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        self.using_mock = not bool(self.api_key)
        if self.api_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.api_key)
                self.client = genai
                self.using_mock = False
                print("✅ Gemini API initialized successfully")
            except ImportError:
                print("⚠️  Gemini library not installed. Install with: pip install google-generativeai")
                print("🔄 Falling back to mock responses")
            except Exception as e:
                print(f"⚠️  Gemini API initialization failed: {e}")
                print("🔄 Falling back to mock responses")
        else:
            print("ℹ️  No Gemini API key provided")
            print("🔄 Using mock responses (set GEMINI_API_KEY environment variable to use real API)")

    def generate_response(self, prompt: str, max_tokens: int = 500) -> str:
        if not self.using_mock:
            try:
                model = self.client.GenerativeModel('gemini-pro')
                response = model.generate_content(prompt)
                return response.text.strip()
            except Exception as e:
                print(f"⚠️  Gemini API call failed: {e}")
                print("🔄 Falling back to mock response")
                return self._generate_mock_response(prompt)
        else:
            return self._generate_mock_response(prompt)

    def _generate_mock_response(self, prompt: str) -> str:
        # Simple mock for demonstration
        return "[Gemini mock response] " + prompt[:100] + ("..." if len(prompt) > 100 else "")

class EmpatheticCodeReviewerGemini:
    def __init__(self, key_type: str = 'openai', api_key: Optional[str] = None):
        self.key_type = key_type.lower()
        if self.key_type == 'gemini':
            self.ai_client = GeminiClient(api_key)
        else:
            from empathetic_code_reviewer import OpenAIClient
            self.ai_client = OpenAIClient(api_key)

    def analyze_comment(self, comment: str, code_snippet: str):
        from empathetic_code_reviewer import EmpatheticCodeReviewer, ReviewType
        return EmpatheticCodeReviewer().analyze_comment(comment, code_snippet)

    def generate_positive_rephrasing(self, comment, review_type, code_snippet):
        prompt = f"You are an exceptionally empathetic and wise senior software engineer with 15+ years of experience. Your role is to transform critical code review comments into constructive, encouraging feedback that builds confidence while teaching best practices.\n\nTransform this critical comment into a positive, empathetic rephrasing that:\n1. Acknowledges something genuinely good about the current code\n2. Reframes the criticism constructively\n3. Shows enthusiasm for helping improve the code\n4. Uses warm, supportive language\n\nOriginal critical comment: \"{comment}\"\nCode context: {code_snippet}\n\nProvide only the positive rephrasing (2-3 sentences max):"
        return self.ai_client.generate_response(prompt, max_tokens=150)

    def generate_why_explanation(self, comment, review_type, code_snippet):
        prompt = f"You are an empathetic senior developer explaining software engineering principles to help a colleague learn and grow.\n\nFor this code review comment: \"{comment}\"\nAnd this code: {code_snippet}\n\nExplain the underlying software engineering principles, best practices, and real-world implications. Include:\n1. Why this improvement matters (performance, maintainability, readability)\n2. How it relates to broader programming principles\n3. Real-world context about when this becomes important\n4. Encouraging perspective on the learning process\n\nProvide a clear, educational explanation (3-4 sentences):"
        return self.ai_client.generate_response(prompt, max_tokens=200)

    def generate_code_improvement(self, comment, code_snippet, review_type):
        prompt = f"You are a senior developer providing code improvement suggestions.\n\nOriginal code:\n{code_snippet}\n\nReview comment: \"{comment}\"\n\nProvide an improved version of the code that addresses the comment. Include:\n1. Clean, production-ready code\n2. Brief inline comments explaining key improvements\n3. Follow Python best practices and conventions\n\nReturn only the improved code with minimal explanatory comments:"
        return self.ai_client.generate_response(prompt, max_tokens=300)

    def process_review(self, input_data: Dict[str, Any]) -> str:
        code_snippet = input_data.get("code_snippet", "")
        review_comments = input_data.get("review_comments", [])
        if not code_snippet or not review_comments:
            raise ValueError("Both 'code_snippet' and 'review_comments' are required in the input JSON.")
        print(f"🔄 Processing {len(review_comments)} review comments...")
        if self.ai_client.using_mock:
            print("📝 Using intelligent mock responses (Gemini)")
        else:
            print(f"🤖 Using {self.key_type.title()} API for enhanced responses")
        report = "# 🤝 Empathetic Code Review Report\n\n"
        report += "Thank you for seeking feedback on your code! Your commitment to improvement and learning is commendable. Let's work together to make this code even better.\n\n"
        report += "## 📋 Code Under Review\n\n"
        report += f"```python\n{code_snippet}\n```\n\n"
        report += "---\n\n"
        comment_types = []
        all_resource_types = []
        for i, comment in enumerate(review_comments, 1):
            print(f"  ⚡ Processing comment {i}/{len(review_comments)}")
            review_type = self.analyze_comment(comment, code_snippet)
            comment_types.append(review_type.value)
            all_resource_types.append(review_type.value)
            severity = analyze_severity(comment)
            badge = get_severity_badge(severity)
            report += f"### 💡 Analysis of Comment #{i}: \"{comment}\" {badge}\n\n"
            try:
                positive_rephrasing = self.generate_positive_rephrasing(comment, review_type, code_snippet)
                report += f"**🌟 Positive Rephrasing:**  \n{positive_rephrasing}\n\n"
            except Exception as e:
                print(f"⚠️  Error generating positive rephrasing: {e}")
                report += f"**🌟 Positive Rephrasing:**  \nThis is a valuable observation that will help improve the code quality!\n\n"
            try:
                why_explanation = self.generate_why_explanation(comment, review_type, code_snippet)
                report += f"**🧠 The 'Why':**  \n{why_explanation}\n\n"
            except Exception as e:
                print(f"⚠️  Error generating explanation: {e}")
                report += f"**🧠 The 'Why':**  \nThis improvement follows software engineering best practices for maintainability and readability.\n\n"
            try:
                code_improvement = self.generate_code_improvement(comment, code_snippet, review_type)
            except Exception as e:
                print(f"⚠️  Error generating code improvement: {e}")
                code_improvement = code_snippet
            report += f"**🔧 Suggested Improvement:**\n```python\n{code_improvement}\n```\n\n"
            report += f"**📝 Code Diff:**\n{generate_code_diff(code_snippet, code_improvement)}\n\n"
            report += f"**🗣️ Plain English Summary:**  \n{plain_english_summary(comment, review_type.value)}\n\n"
            resource_links = get_resource_links(review_type.value)
            if resource_links:
                report += "**📚 Further Reading:**  \n" + format_resource_links(resource_links) + "\n\n"
            if i < len(review_comments):
                report += "---\n\n"
        report += "## 🌟 Holistic Summary\n\n"
        report += generate_holistic_summary(comment_types) + "\n\n"
        report += "**🗣️ Plain English Summary:**  \n"
        if comment_types:
            from collections import Counter
            most_common_type = Counter(comment_types).most_common(1)[0][0]
            report += plain_english_summary("", most_common_type) + "\n\n"
        else:
            report += "Great job! No major issues were found.\n\n"
        unique_links = aggregate_resource_links(all_resource_types)
        if unique_links:
            report += "---\n**🔗 All Resources Mentioned:**\n" + format_resource_links(unique_links) + "\n\n"
        if self.ai_client.using_mock:
            report += f"---\n*Note: This report was generated using intelligent mock responses. Set your {self.key_type.upper()}_API_KEY environment variable to enable AI-powered responses.*"
        else:
            report += f"---\n*This report was enhanced with {self.key_type.title()}-powered responses for maximum empathy and educational value.*"
        return report

def main():
    print("🤝 Empathetic Code Reviewer (Gemini/OpenAI selectable)")
    print("=" * 60)
    key_type = os.getenv('AI_KEY_TYPE', 'openai')
    api_key = os.getenv('GEMINI_API_KEY') if key_type == 'gemini' else os.getenv('OPENAI_API_KEY')
    print(f"Selected key type: {key_type}")
    if api_key:
        print(f"✅ {key_type.title()} API key found in environment")
    else:
        print(f"ℹ️  No {key_type.title()} API key found. Using intelligent mock responses.")
        print(f"💡 To use {key_type.title()} API: export {key_type.upper()}_API_KEY='your-key-here'")
    print()
    example_input = {
        "code_snippet": """def get_active_users(users):\n    results = []\n    for u in users:\n        if u.is_active == True and u.profile_complete == True:\n            results.append(u)\n    return results""",
        "review_comments": [
            "This is inefficient. Don't loop twice conceptually.",
            "Variable 'u' is a bad name.",
            "Boolean comparison '== True' is redundant."
        ]
    }
    reviewer = EmpatheticCodeReviewerGemini(key_type, api_key)
    try:
        markdown_report = reviewer.process_review(example_input)
        print("\n" + "="*80)
        print("EMPATHETIC CODE REVIEW REPORT")
        print("="*80)
        print(markdown_report)
        print("="*80)
        filename = f"empathetic_review_report_{key_type}.md"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(markdown_report)
        print(f"\n✅ Report saved to '{filename}'")
    except Exception as e:
        print(f"❌ Error processing review: {e}")

if __name__ == "__main__":
    main()
