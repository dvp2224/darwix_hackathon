# 🤝 Empathetic Code Reviewer

**Transforming Critical Feedback into Constructive Growth**

---

## 🚀 Overview

Empathetic Code Reviewer is an AI-powered tool that transforms blunt, critical code review comments into supportive, educational, and actionable feedback. It bridges the communication gap between developers by rephrasing feedback with empathy, explaining the "why" behind suggestions, and providing concrete code improvements—all in a beautifully formatted Markdown report.

- **Supports both OpenAI (GPT) and Google Gemini APIs**
- **Modular, extensible, and hackathon-ready**
- **Accessible output with plain English summaries and code diffs**
- **Built-in analytics for principle distribution, positivity, and more**

---

## ✨ Features

- **Empathetic Rephrasing:** Turns harsh feedback into positive, confidence-building suggestions.
- **Educational Explanations:** Explains the underlying software engineering principles.
- **Concrete Code Improvements:** Shows before/after code and inline diffs.
- **Resource Links:** Recommends further reading for each suggestion.
- **Severity Badges:** Highlights the tone/severity of each comment.
- **Holistic & Accessible Summaries:** Includes a plain English summary for accessibility.
- **API Choice:** Easily switch between OpenAI and Gemini by setting an environment variable.
- **Analytics:** Prints principle distribution, positivity score, average explanation length, and resource link count after each run.
- **Developer Level Adaptation:** Set `DEVELOPER_LEVEL` (junior, mid, senior) to tailor explanations and tone.
- **Persona Tuning:** Set `PERSONA` (mentor, peer, principal) to change the reviewer's style.
- **Configurable Pedagogy Depth:** Set `PEDAGOGY_DEPTH` (0-1) to control explanation detail.
- **Self-Critique Multi-Pass:** Set `SELF_CRITIQUE_PASSES` to have the AI review and improve its own output multiple times.
- **Batch Processing & JSON Output:** Set `BATCH_INPUT` to a file with multiple reviews and `EMIT_JSON=true` for JSON output.

---

## 🛠️ Installation

1. **Clone the repository:**
   ```sh
   git clone <your-repo-url>
   cd <your-repo-folder>
   ```
2. **(Optional) Create a virtual environment:**
   ```sh
   python3 -m venv venv
   source venv/bin/activate
   ```
3. **Install dependencies:**
   ```sh
   pip install -r requirements.txt
   # For OpenAI support:
   pip install openai
   # For Gemini support:
   pip install google-generativeai
   ```

---

## ⚡ Usage

### 1. **Prepare Your Input**

Create a JSON file (e.g., `input.json`) with the following structure:
```json
{
  "code_snippet": "def get_active_users(users):\n    results = []\n    for u in users:\n        if u.is_active == True and u.profile_complete == True:\n            results.append(u)\n    return results",
  "review_comments": [
    "This is inefficient. Don't loop twice conceptually.",
    "Variable 'u' is a bad name.",
    "Boolean comparison '== True' is redundant."
  ]
}
```

### 2. **Set Your API Key and Options**

- **For OpenAI:**
  ```sh
  export OPENAI_API_KEY='your-openai-key-here'
  export AI_KEY_TYPE='openai'
  ```
- **For Gemini:**
  ```sh
  export GEMINI_API_KEY='your-gemini-key-here'
  export AI_KEY_TYPE='gemini'
  ```

#### Optional Advanced Parameters

- `export DEVELOPER_LEVEL=junior`  # or mid, senior
- `export PERSONA=mentor`          # or peer, principal
- `export PEDAGOGY_DEPTH=0.8`     # 0 (concise) to 1 (very detailed)
- `export SELF_CRITIQUE_PASSES=2` # number of self-critique passes
- `export BATCH_INPUT=batch.json` # path to batch input file
- `export EMIT_JSON=true`         # output JSON instead of Markdown

### 3. **Run the Reviewer**

- **OpenAI version:**
  ```sh
  python3 empathetic_code_reviewer.py
  ```
- **Gemini version:**
  ```sh
  python3 empathetic_code_reviewer_gemini.py
  ```

The output Markdown report will be saved as `empathetic_review_report.md` or `empathetic_review_report_gemini.md`.

---

## 🧩 Project Structure

```
├── empathetic_code_reviewer.py            # Main OpenAI-based reviewer
├── empathetic_code_reviewer_gemini.py     # Gemini/OpenAI switchable reviewer
├── empathetic_enhancements.py             # Modular enhancements (diffs, badges, etc.)
├── analytics.py                           # Analytics and heuristics
├── input.json                             # Example input file
├── empathetic_review_report.md            # Output report (generated)
├── requirements.txt                       # Python dependencies
```

---

## 📝 Example Output

See `empathetic_review_report.md` for a sample Markdown report, including:
- Positive rephrasing
- The "Why"
- Suggested improvement (with code diff)
- Resource links
- Severity badges
- Plain English summary
- **Analytics summary printed in the console**
- **Persona, developer level, and pedagogy depth reflected in explanations**
- **Batch and JSON output supported**

---
<img width="970" height="334" alt="image" src="https://github.com/user-attachments/assets/c3738dcc-e747-455d-96d1-18b0ace0e170" />


## 💡 Customization & Extensibility
- Add new review types, resources, or output formats by editing `empathetic_enhancements.py`.
- Plug in your own prompt engineering or AI models.
- Easily adapt for other languages or accessibility needs.

---

## 🏆Evaluation
- **Functionality:** Handles all required input/output and edge cases.
- **AI Output Quality:** Sophisticated prompt engineering for nuanced, context-aware feedback.
- **Code Quality:** Modular, well-documented, and easy to extend.
- **Innovation:** Features like code diffs, severity badges, accessibility summaries, and analytics.

---

## 🙏 Acknowledgements
- Built for the "Freedom from Mundane: AI for a Smarter Life" hackathon.
- Powered by OpenAI and Google Gemini APIs.

---

## ❓ Questions / Feedback
Open an issue or pull request, or contact the author for support or suggestions!
