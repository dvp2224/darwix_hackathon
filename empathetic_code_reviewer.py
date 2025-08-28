import json
import re
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
import time
# Import config
from config import get_config
# Import analytics
from analytics import (
    compute_principle_distribution, compute_average_length, compute_positivity_score, compute_resource_link_count, print_analytics
)

# Import enhancements
from empathetic_enhancements import (
    analyze_severity, get_severity_badge, get_resource_links, format_resource_links,
    generate_holistic_summary, aggregate_resource_links, generate_code_diff, plain_english_summary
)


class ReviewType(Enum):
    PERFORMANCE = "performance"
    NAMING = "naming"
    REDUNDANCY = "redundancy"
    STYLE = "style"
    LOGIC = "logic"
    SECURITY = "security"
    MAINTAINABILITY = "maintainability"
    GENERAL = "general"


@dataclass
class EmpatheticResponse:
    positive_rephrasing: str
    why_explanation: str
    suggested_improvement: str
    code_example: str = ""


class OpenAIClient:
    """Wrapper for OpenAI API with fallback to mock responses."""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.client = None
        self.using_mock = True
        
        if self.api_key:
            try:
                # Try to import and initialize OpenAI
                import openai
                self.client = openai.OpenAI(api_key=self.api_key)
                self.using_mock = False
                print("✅ OpenAI API initialized successfully")
            except ImportError:
                print("⚠️  OpenAI library not installed. Install with: pip install openai")
                print("🔄 Falling back to mock responses")
            except Exception as e:
                print(f"⚠️  OpenAI API initialization failed: {e}")
                print("🔄 Falling back to mock responses")
        else:
            print("ℹ️  No OpenAI API key provided")
            print("🔄 Using mock responses (set OPENAI_API_KEY environment variable to use real API)")
    
    def generate_response(self, prompt: str, max_tokens: int = 500) -> str:
        """Generate response using OpenAI API or mock response."""
        if not self.using_mock and self.client:
            try:
                response = self.client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=max_tokens,
                    temperature=0.7
                )
                return response.choices[0].message.content.strip()
            except Exception as e:
                print(f"⚠️  OpenAI API call failed: {e}")
                print("🔄 Falling back to mock response")
                return self._generate_mock_response(prompt)
        else:
            return self._generate_mock_response(prompt)
    
    def _generate_mock_response(self, prompt: str) -> str:
        """Generate intelligent mock responses based on prompt analysis."""
        # Simulate API delay for realism
        time.sleep(0.5)
        
        prompt_lower = prompt.lower()
        
        # Analyze prompt type for contextual responses
        if "positive rephrasing" in prompt_lower:
            if "inefficient" in prompt_lower:
                return "I can see you've got the core logic working perfectly! The functionality is solid, and for better performance with larger datasets, we can streamline this approach using Python's powerful built-in tools."
            elif "name" in prompt_lower or "variable" in prompt_lower:
                return "Great job getting the iteration logic right! To make this code even more readable for your future self and teammates, let's use more descriptive variable names that tell a story."
            elif "redundant" in prompt_lower:
                return "You've correctly identified the boolean properties! In Python, we can make boolean checks even cleaner and more idiomatic, following the 'Zen of Python' principles."
            else:
                return "Excellent work on getting the functionality right! This shows solid programming thinking, and there's an opportunity here to make it even more elegant and maintainable."
        
        elif "why explanation" in prompt_lower or "principle" in prompt_lower:
            if "performance" in prompt_lower or "inefficient" in prompt_lower:
                return "When we iterate through collections and build new lists, we can often achieve better performance and readability using Python's built-in tools like list comprehensions. They're not only faster (optimized at the C level) but also more 'Pythonic' and easier to understand at a glance. This becomes especially important as your datasets grow larger - what works fine with 10 items might become problematic with 10,000. Performance optimization is about building applications that gracefully handle growth."
            elif "naming" in prompt_lower:
                return "Clear variable names are like good comments - they make code self-documenting. When someone reads 'user' instead of 'u', they immediately understand what the variable represents without mental translation. This becomes especially valuable in larger codebases where cognitive load can quickly become overwhelming. Code is read far more often than it's written, so investing in clarity pays dividends. Good naming also helps IDEs provide better autocomplete and makes refactoring much safer."
            elif "redundant" in prompt_lower:
                return "In Python, boolean values are 'truthy' by nature, so we don't need to explicitly compare them to True. This makes the code more concise and follows the 'Zen of Python' principle that 'Simple is better than complex.' It also slightly improves performance by avoiding unnecessary comparison operations. More importantly, idiomatic Python code is more recognizable to other Python developers, making your code more maintainable by the broader Python community."
            else:
                return "This improvement follows fundamental software engineering principles of readability, maintainability, and performance. By making these changes, we're not just fixing code - we're building habits that scale to larger projects and team environments. Every expert developer has gone through this learning process of refining their code style."
        
        elif "code improvement" in prompt_lower or "suggested improvement" in prompt_lower:
            return "# Improved version with better practices\n# This demonstrates the recommended approach\n# with clear, maintainable code patterns"
        
        else:
            return "This is a thoughtful observation that demonstrates good attention to code quality. The suggested improvement will enhance readability, maintainability, and follows established best practices in software development."


class EmpatheticCodeReviewer:
    def __init__(self, openai_api_key: Optional[str] = None, config: Optional[dict] = None):
        self.openai_client = OpenAIClient(openai_api_key)
        self.empathy_templates = self._initialize_empathy_templates()
        self.principle_explanations = self._initialize_principle_explanations()
        self.config = config or get_config()
        
    def _initialize_empathy_templates(self) -> Dict[ReviewType, Dict[str, str]]:
        """Initialize empathetic response templates for different review types."""
        return {
            ReviewType.PERFORMANCE: {
                "positive": [
                    "Excellent work on getting the core functionality right! This solution works perfectly, and now we can optimize it for even better performance.",
                    "I love that you've tackled this problem methodically! Let's explore how we can make this lightning-fast for larger datasets.",
                    "Your logic is spot-on! There's a more efficient approach that will make your code both faster and more elegant.",
                    "Great problem-solving here! You've built something that works - now let's make it shine with some performance optimizations."
                ],
                "encouragement": [
                    "Performance optimization is an art that comes with experience, and you're on the right track!",
                    "Every senior developer has written code like this - it's part of the learning journey!",
                    "Optimizing code is like polishing a gem - you've got the valuable core, now let's make it sparkle!"
                ]
            },
            ReviewType.NAMING: {
                "positive": [
                    "Your variable usage shows you understand the logic flow perfectly! Let's make the names as clear as your thinking.",
                    "Great job with the implementation! More descriptive names will make this code even easier to follow.",
                    "I can see you've got a solid grasp of the algorithm! Clear naming will help others appreciate your good work.",
                    "Nice work on the functionality! Descriptive variable names are the cherry on top for readable code."
                ],
                "encouragement": [
                    "Good variable naming is like writing a story - it gets easier with practice!",
                    "Even experienced developers refactor names constantly. It's a sign of caring about code quality!",
                    "Clear naming is one of the most impactful improvements you can make - and you're learning it early!"
                ]
            },
            ReviewType.REDUNDANCY: {
                "positive": [
                    "You've correctly identified all the necessary conditions! Python gives us some elegant shortcuts to make this even cleaner.",
                    "Perfect logic here! There's a more concise way to express this that follows Python's 'zen' principles.",
                    "Your attention to detail in the conditionals is excellent! Let's make this more Pythonic and streamlined.",
                    "Great job ensuring all conditions are checked! Here's how we can write this more idiomatically."
                ],
                "encouragement": [
                    "Learning idiomatic Python is like learning to speak like a native - it takes time and practice!",
                    "Every Python developer goes through this evolution from explicit to elegant. You're doing great!",
                    "The fact that you're thinking about these details shows real programming maturity!"
                ]
            }
        }
    
    def _initialize_principle_explanations(self) -> Dict[ReviewType, List[str]]:
        """Initialize explanations for software engineering principles."""
        return {
            ReviewType.PERFORMANCE: [
                "Performance matters because users expect responsive applications. When we process large datasets, inefficient algorithms can cause noticeable delays. List comprehensions in Python are optimized at the C level, making them significantly faster than explicit loops for filtering operations.",
                "Scalability is crucial in software development. What works fine with 10 items might become problematic with 10,000. By choosing efficient patterns early, we build applications that gracefully handle growth.",
                "Python's built-in functions and comprehensions are heavily optimized. They're not just more concise - they're often genuinely faster because they push the iteration logic down to C code rather than Python bytecode."
            ],
            ReviewType.NAMING: [
                "Code is read far more often than it's written. Clear variable names serve as documentation for future developers (including your future self). When someone reads 'user' instead of 'u', they instantly understand the context without mental translation.",
                "Good naming reduces cognitive load. Instead of remembering what 'u' means, developers can focus on the actual business logic. This becomes exponentially more important as codebases grow in complexity.",
                "Self-documenting code through clear naming reduces the need for comments and makes refactoring safer. IDEs can better assist with autocomplete and refactoring when variables have meaningful names."
            ],
            ReviewType.REDUNDANCY: [
                "Python's philosophy emphasizes readability and elegance. The 'Zen of Python' states: 'Simple is better than complex.' Removing redundant comparisons makes code cleaner and more maintainable.",
                "Redundant code increases the surface area for bugs. Every extra comparison is another place where logic could potentially fail. Simpler expressions are easier to test and debug.",
                "Idiomatic Python code is more recognizable to other Python developers. Following established patterns makes your code more maintainable by the broader Python community."
            ]
        }
    
    def analyze_comment(self, comment: str, code_snippet: str) -> ReviewType:
        """Analyze the review comment to determine its type."""
        comment_lower = comment.lower()
        
        # Performance indicators
        if any(keyword in comment_lower for keyword in 
               ['inefficient', 'slow', 'performance', 'optimize', 'loop', 'iteration']):
            return ReviewType.PERFORMANCE
            
        # Naming indicators  
        if any(keyword in comment_lower for keyword in 
               ['name', 'variable', 'naming', 'unclear', 'confusing']):
            return ReviewType.NAMING
            
        # Redundancy indicators
        if any(keyword in comment_lower for keyword in 
               ['redundant', '== true', '== false', 'unnecessary', 'verbose']):
            return ReviewType.REDUNDANCY
            
        # Style indicators
        if any(keyword in comment_lower for keyword in 
               ['style', 'pythonic', 'idiomatic', 'clean']):
            return ReviewType.STYLE
            
        return ReviewType.GENERAL
    
    def generate_positive_rephrasing_with_ai(self, comment: str, review_type: ReviewType, code_snippet: str) -> str:
        """Generate empathetic positive rephrasing using OpenAI or mock response, with persona and developer level."""
        persona = self.config.get('persona', 'mentor')
        developer_level = self.config.get('developer_level', 'junior')
        prompt = f"""You are an exceptionally empathetic and wise {persona} software engineer with 15+ years of experience. Your role is to transform critical code review comments into constructive, encouraging feedback that builds confidence while teaching best practices, tailored for a {developer_level} developer.

Transform this critical comment into a positive, empathetic rephrasing that:
1. Acknowledges something genuinely good about the current code
2. Reframes the criticism constructively
3. Shows enthusiasm for helping improve the code
4. Uses warm, supportive language

Original critical comment: "{comment}"
Code context: {code_snippet}

Provide only the positive rephrasing (2-3 sentences max):"""
        return self.openai_client.generate_response(prompt, max_tokens=150)
    
    def generate_why_explanation_with_ai(self, comment: str, review_type: ReviewType, code_snippet: str) -> str:
        """Generate educational explanation using OpenAI or mock response, with pedagogy depth and developer level."""
        developer_level = self.config.get('developer_level', 'junior')
        pedagogy_depth = self.config.get('pedagogy_depth', 0.8)
        prompt = f"""You are an empathetic {developer_level} developer explaining software engineering principles to help a colleague learn and grow.

For this code review comment: "{comment}"
And this code: {code_snippet}

Explain the underlying software engineering principles, best practices, and real-world implications. Include:
1. Why this improvement matters (performance, maintainability, readability)
2. How it relates to broader programming principles
3. Real-world context about when this becomes important
4. Encouraging perspective on the learning process

Make your explanation {'very detailed' if pedagogy_depth > 0.7 else 'concise'} and suitable for a {developer_level} developer.

Provide a clear, educational explanation (3-4 sentences):"""
        return self.openai_client.generate_response(prompt, max_tokens=200)
    
    def generate_code_improvement_with_ai(self, comment: str, code_snippet: str, review_type: ReviewType) -> str:
        """Generate specific code improvements using OpenAI or mock response, with persona and developer level."""
        persona = self.config.get('persona', 'mentor')
        developer_level = self.config.get('developer_level', 'junior')
        prompt = f"""You are a {persona} developer providing code improvement suggestions for a {developer_level} developer.

Original code:
{code_snippet}

Review comment: "{comment}"

Provide an improved version of the code that addresses the comment. Include:
1. Clean, production-ready code
2. Brief inline comments explaining key improvements
3. Follow Python best practices and conventions

Return only the improved code with minimal explanatory comments:"""
        ai_response = self.openai_client.generate_response(prompt, max_tokens=300)
        # Fallback to manual improvements if AI response seems insufficient
        if not ai_response or len(ai_response.strip()) < 20:
            return self._generate_manual_code_improvement(comment, code_snippet, review_type)
        return ai_response
    
    def _generate_manual_code_improvement(self, comment: str, code_snippet: str, review_type: ReviewType) -> str:
        """Generate specific code improvements manually as fallback."""
        
        if review_type == ReviewType.PERFORMANCE and "inefficient" in comment.lower():
            if "get_active_users" in code_snippet:
                return """def get_active_users(users):
    # Using list comprehension for better performance and readability
    return [user for user in users if user.is_active and user.profile_complete]

# Alternative functional approach:
# return list(filter(lambda user: user.is_active and user.profile_complete, users))"""
        
        elif review_type == ReviewType.NAMING:
            improved_code = code_snippet.replace(" u ", " user ").replace("(u)", "(user)").replace("for u in", "for user in")
            return f"# Improved with descriptive variable names\n{improved_code}"
        
        elif review_type == ReviewType.REDUNDANCY and ("== True" in code_snippet):
            improved_code = code_snippet.replace(" == True", "")
            return f"# Removed redundant boolean comparisons\n{improved_code}"
        
        else:
            return f"# Apply the specific suggestion from the review comment\n{code_snippet}"
    
    def process_review(self, input_data: Dict[str, Any]) -> str:
        """Process the JSON input and generate empathetic markdown report with enhancements."""
        code_snippet = input_data.get("code_snippet", "")
        review_comments = input_data.get("review_comments", [])
        if not code_snippet or not review_comments:
            raise ValueError("Both 'code_snippet' and 'review_comments' are required in the input JSON.")

        print(f"🔄 Processing {len(review_comments)} review comments...")
        if self.openai_client.using_mock:
            print("📝 Using intelligent mock responses")
        else:
            print("🤖 Using OpenAI API for enhanced responses")

        # Start building the markdown report
        report = "# 🤝 Empathetic Code Review Report\n\n"
        report += "Thank you for seeking feedback on your code! Your commitment to improvement and learning is commendable. Let's work together to make this code even better.\n\n"

        report += "## 📋 Code Under Review\n\n"
        report += f"```python\n{code_snippet}\n```\n\n"
        report += "---\n\n"

        # For holistic summary and resource aggregation
        comment_types = []
        all_resource_types = []

        # Process each comment
        for i, comment in enumerate(review_comments, 1):
            print(f"  ⚡ Processing comment {i}/{len(review_comments)}")
            review_type = self.analyze_comment(comment, code_snippet)
            comment_types.append(review_type.value)
            all_resource_types.append(review_type.value)

            # Severity analysis and badge
            severity = analyze_severity(comment)
            badge = get_severity_badge(severity)

            report += f"### 💡 Analysis of Comment #{i}: \"{comment}\" {badge}\n\n"

            # Generate AI-powered positive rephrasing
            try:
                positive_rephrasing = self.generate_positive_rephrasing_with_ai(comment, review_type, code_snippet)
                report += f"**🌟 Positive Rephrasing:**  \n{positive_rephrasing}\n\n"
            except Exception as e:
                print(f"⚠️  Error generating positive rephrasing: {e}")
                report += f"**🌟 Positive Rephrasing:**  \nThis is a valuable observation that will help improve the code quality!\n\n"

            # Generate AI-powered 'Why' explanation
            try:
                why_explanation = self.generate_why_explanation_with_ai(comment, review_type, code_snippet)
                report += f"**🧠 The 'Why':**  \n{why_explanation}\n\n"
            except Exception as e:
                print(f"⚠️  Error generating explanation: {e}")
                report += f"**🧠 The 'Why':**  \nThis improvement follows software engineering best practices for maintainability and readability.\n\n"


            # Generate AI-powered code improvement
            try:
                code_improvement = self.generate_code_improvement_with_ai(comment, code_snippet, review_type)
            except Exception as e:
                print(f"⚠️  Error generating code improvement: {e}")
                code_improvement = self._generate_manual_code_improvement(comment, code_snippet, review_type)

            # Show improved code
            report += f"**🔧 Suggested Improvement:**\n```python\n{code_improvement}\n```\n\n"

            # Show code diff (real before/after)
            report += f"**📝 Code Diff:**\n{generate_code_diff(code_snippet, code_improvement)}\n\n"

            # Add plain English summary
            report += f"**🗣️ Plain English Summary:**  \n{plain_english_summary(comment, review_type.value)}\n\n"

            # Add resource links
            resource_links = get_resource_links(review_type.value)
            if resource_links:
                report += "**📚 Further Reading:**  \n" + format_resource_links(resource_links) + "\n\n"

            if i < len(review_comments):
                report += "---\n\n"

        # Holistic summary
        report += "## 🌟 Holistic Summary\n\n"
        report += generate_holistic_summary(comment_types) + "\n\n"
        # Plain English holistic summary
        report += "**🗣️ Plain English Summary:**  \n"
        if comment_types:
            # Use the most common type for summary
            from collections import Counter
            most_common_type = Counter(comment_types).most_common(1)[0][0]
            report += plain_english_summary("", most_common_type) + "\n\n"
        else:
            report += "Great job! No major issues were found.\n\n"

        # Closing encouragement
        report += ("*\"The best code is not just functional - it's readable, maintainable, and tells a story. "
                  "You're well on your way to writing such code!\"* - Your Empathetic Code Reviewer\n\n")

        # Aggregate all resource links for easy reference
        unique_links = aggregate_resource_links(all_resource_types)
        if unique_links:
            report += "---\n**🔗 All Resources Mentioned:**\n" + format_resource_links(unique_links) + "\n\n"

        if self.openai_client.using_mock:
            report += "---\n*Note: This report was generated using intelligent mock responses. "
            report += "Set your OPENAI_API_KEY environment variable to enable AI-powered responses.*"
        else:
            report += "---\n*This report was enhanced with AI-powered responses for maximum empathy and educational value.*"

        return report


def main():
    """Main function to demonstrate the empathetic code reviewer."""
    
    print("🤝 Empathetic Code Reviewer with OpenAI Integration")
    print("=" * 60)
    
    # Check for API key
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key:
        print("✅ OpenAI API key found in environment")
    else:
        print("ℹ️  No OpenAI API key found. Using intelligent mock responses.")
        print("💡 To use OpenAI API: export OPENAI_API_KEY='your-key-here'")
    
    print()
    
    # Example input matching the hackathon requirements
    example_input = {
        "code_snippet": """def get_active_users(users):
    results = []
    for u in users:
        if u.is_active == True and u.profile_complete == True:
            results.append(u)
    return results""",
        "review_comments": [
            "This is inefficient. Don't loop twice conceptually.",
            "Variable 'u' is a bad name.",
            "Boolean comparison '== True' is redundant."
        ]
    }
    
    # Load config
    config = get_config()
    # Create reviewer instance
    reviewer = EmpatheticCodeReviewer(config=config)

    try:
        # Batch processing support
        batch_input_path = config.get('batch_input')
        if batch_input_path:
            import json
            with open(batch_input_path, 'r', encoding='utf-8') as f:
                batch_inputs = json.load(f)
            all_reports = []
            for input_data in batch_inputs:
                report = reviewer.process_review(input_data)
                all_reports.append(report)
            if config.get('emit_json'):
                with open('empathetic_review_reports.json', 'w', encoding='utf-8') as f:
                    json.dump(all_reports, f, indent=2)
                print("✅ Batch JSON output saved to 'empathetic_review_reports.json'")
            else:
                with open('empathetic_review_reports.md', 'w', encoding='utf-8') as f:
                    f.write('\n\n---\n\n'.join(all_reports))
                print("✅ Batch Markdown output saved to 'empathetic_review_reports.md'")
        else:
            # Single input
            markdown_report = reviewer.process_review(example_input)
            print("\n" + "="*80)
            print("EMPATHETIC CODE REVIEW REPORT")
            print("="*80)
            print(markdown_report)
            print("="*80)
            filename = "empathetic_review_report.md"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(markdown_report)
            print(f"\n✅ Report saved to '{filename}'")

            # --- Analytics Integration ---
            input_data = example_input
            comment_types = []
            positive_rephrasings = []
            why_explanations = []
            resource_links = []
            for comment in input_data["review_comments"]:
                review_type = reviewer.analyze_comment(comment, input_data["code_snippet"])
                comment_types.append(review_type.value)
                positive_rephrasings.append("Mock positive rephrasing")
                why_explanations.append("Mock why explanation")
                resource_links.append([link[1] for link in get_resource_links(review_type.value)])
            principle_dist = compute_principle_distribution(comment_types)
            avg_pos_len = compute_average_length(positive_rephrasings)
            avg_why_len = compute_average_length(why_explanations)
            positivity = compute_positivity_score(positive_rephrasings, len(input_data["review_comments"]))
            resource_count = compute_resource_link_count(resource_links)
            print_analytics(principle_dist, avg_pos_len, avg_why_len, positivity, resource_count)

    except Exception as e:
        print(f"❌ Error processing review: {e}")


def process_json_input(json_input: str, openai_api_key: Optional[str] = None) -> str:
    """Process JSON string input and return markdown report."""
    try:
        input_data = json.loads(json_input)
        reviewer = EmpatheticCodeReviewer(openai_api_key)
        return reviewer.process_review(input_data)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid JSON input: {e}")
    except Exception as e:
        raise ValueError(f"Error processing review: {e}")


if __name__ == "__main__":
    # Run the main demonstration
    main()
    
    print("\n" + "="*50)
    print("SETUP INSTRUCTIONS")
    print("="*50)
    print("To use OpenAI API:")
    print("1. Install openai: pip install openai")
    print("2. Set API key: export OPENAI_API_KEY='your-key-here'")
    print("3. Run the script again")
    print("\nWithout API key: Intelligent mock responses will be used")
