# AI Study Assistant - Syllabus Cracker Module

Welcome to the **Syllabus Cracker**, an intelligent microservice added to the AI Study Assistant. Instead of just "calling an API," this architecture focuses on robust input handling, deterministic structured outputs, and effective context management.

## 🏗️ Architecture Design (Monolith to Modular)

To build a professional, maintainable, and robust AI application, the logic was refactored into focused modules:

1. **`main.py`**: The Presentation Layer (Frontend built with Streamlit). Handles user interactions, file uploads, and UI state.
2. **`engine.py`**: The core Logic Engine. It manages internal data models, PDF extraction, and direct AI communication.
3. **Data Models (Pydantic)**: Defines `StudyStep` and `SyllabusPlan`, enforcing strict typing for AI-returned schemas.

## 🎯 Key Highlights for Interview and Evaluation

If you are evaluating this project, here are the core technical problems solved:

### 1. Handling Context Windows & Cost Optimization
*Syllabus files can be incredibly long. Directly tossing a 50-page PDF into an LLM is a bad anti-pattern.*
- **Solution:** We strictly slice the extracted text before passing it to the model (`sliced_text = pdf_text[:25000]`). By doing this, we keep token limits within the threshold of `gpt-4o-mini`, reducing API costs. We only need the core roadmap details, saving on context window space overhead.
- **Tools used:** `PyMuPDF` (fitz) reading bytes directly from Streamlit `getvalue()`—avoiding unnecessary I/O writes to the server disk.

### 2. Structured Outputs vs. Text Generation
*A major weakness of basic AI integration is unpredictable response text that crashes parsing functions.*
- **Solution:** Instead of asking the model to just "reply in JSON", we strictly enforce the output format using OpenAI's `response_format={"type": "json_object"}`.
- Further, we internally defined `Pydantic` models (`StudyStep` and `SyllabusPlan`). The parsed dictionary from the AI is verified to see if it matches the frontend's expected properties, guaranteeing system stability.

### 3. Graceful Error Handling
*APIs fail. Files get corrupted.*
- **Solution:** Errors from PyMuPDF (when reading bad files), `JSONDecodeError` (from malformed AI outputs), and exceptions from OpenAI (API Keys missing, rate-limiting) are explicitly caught in `engine.py`. They are wrapped into safe exceptions which Streamlit gracefully catches and displays using `st.error()` without crashing the main application thread.
