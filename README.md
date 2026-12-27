![Contract Analyzer UI](screenshot1.png)
## Execution Lifecycle

1. **Key Resolution**: Checks `st.secrets["GEMINI_API_KEY"]` first, then falls back to the `GEMINI_API_KEY` environment variable.
2. **Document Staging**: On first upload (or when a different file is selected), rewinds the buffer and uploads the PDF via the Files API, storing the returned handle in `st.session_state`.
3. **Prompt Dispatch**: Maps user actions (`Summarize Document`, `List unusual clauses`, or `Ask question`) to prompts instructing the model to stay grounded in the attached contract and cite sections/pages when available.
4. **Rendering**: Persists `(title, output_text)` in session state and renders it in the main workspace.

---

## Project Structure

```text
contract-analyzer/
├── app.py                  # Main Streamlit application & UI/API orchestration
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── .gitignore              # Excludes venvs, caches, env files, and local secrets
```

---

## Prerequisites

- **Python**: 3.10+ recommended
- **Gemini API Key**: Obtainable from Google AI Studio
- **Git**: For version control and Streamlit Community Cloud deployment

---

## Installation & Local Setup

1. **Clone the repository**

   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/contract-analyzer.git
   cd contract-analyzer
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv .venv

   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1

   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

   Example `requirements.txt`:

   ```text
   streamlit
   google-genai
   ```

4. **Configure secrets locally**

   Create `.streamlit/secrets.toml` (already listed in `.gitignore`):

   ```toml
   GEMINI_API_KEY = "your_gemini_api_key_here"
   ```

   Alternatively, export an environment variable in your shell:

   ```bash
   # PowerShell
   $env:GEMINI_API_KEY="your_gemini_api_key_here"

   # bash / zsh
   export GEMINI_API_KEY="your_gemini_api_key_here"
   ```

5. **Run the app**

   ```bash
   streamlit run app.py
   ```

   Open the local URL printed in the terminal (typically `http://localhost:8501`).

---

## Deployment (Streamlit Community Cloud)

1. Push your repository to a public (or authorized) GitHub branch (`main`).
2. Sign in to [share.streamlit.io](https://share.streamlit.io/) with GitHub.
3. Click **Create app**, select your repository, branch `main`, and main file path `app.py`.
4. Open **Advanced settings → Secrets** and add:

   ```toml
   GEMINI_API_KEY = "your_gemini_api_key_here"
   ```

5. Deploy and monitor the build logs. Future pushes to `main` trigger automatic redeployment.

---

## Configuration & Security

| Setting / Artifact | Purpose | Committed to Git? |
| :--- | :--- | :--- |
| `.streamlit/secrets.toml` | Local API key storage for Streamlit | **No** (via `.gitignore`) |
| `.env` | Optional local environment variables | **No** (via `.gitignore`) |
| Cloud Secrets | Runtime secret injection on Streamlit Cloud | Managed in UI |
| `GEMINI_API_KEY` | Authenticates requests to the GenAI SDK | Never hardcode in `app.py` |

If a key is ever committed by mistake, revoke/rotate it immediately in Google AI Studio—removing it in a later commit does not purge prior Git history.

---

## Usage Examples

- **Residential / Commercial Lease Review**: Upload a sample lease PDF, click **List unusual clauses** to inspect asymmetric repair/improvement reimbursement terms, then ask *"What is the notice period and how is it calculated?"*
- **Service Agreement Triage**: Summarize deliverables and payment milestones before a redline pass.

---

## Design Decisions & Trade-offs

- **Native Document Upload vs. Manual Chunking/RAG**: Passing the PDF via the Files API preserves page/clause context natively for typical contracts without introducing brittle chunk-boundary splits on short-to-medium files. For massive contract repositories or multi-document retrieval, a dedicated vector-store RAG pipeline remains the next architectural step.
- **Session Caching by `(name, size)`**: Fast and effective for preventing re-uploads during reruns, though replacing two different files that happen to share the exact same name and byte length would require a content hash (`sha256`) for strict invalidation.
- **Minimal Frontend Footprint**: Pure Streamlit + targeted CSS keeps maintenance low and deployment friction near zero compared to maintaining a separate React + FastAPI stack.

---

## Limitations & Error Handling

- **Scanned / Image-Only PDFs**: Quality depends on document readability and model OCR performance; low-resolution scans may yield incomplete citations.
- **No Multi-Turn Chat Memory Yet**: Each custom question is evaluated against the uploaded document rather than maintaining a full threaded negotiation transcript.
- **Top-Level Exception Surface**: Errors are caught and surfaced via `st.error(...)`; productionizing further would separate upload failures, quota/rate-limit errors, and empty-response states.

---

## Roadmap & Future Improvements

- [ ] Content-hash (`SHA-256`) cache keys for stricter file-change detection
- [ ] Explicit language selector (`Auto / Polish / English`) and exportable Markdown/PDF report download
- [ ] Source-highlight / citation verification pass and structured JSON risk schema
- [ ] Automated smoke tests and CI checks (`ruff` / `pytest`)
- [ ] Optional hybrid RAG retrieval mode for multi-contract datarooms

---

## Disclaimer

This project is provided for educational, research, and demonstration purposes only and **does not constitute legal advice**. Outputs may contain omissions, misinterpretations, or hallucinations. Always have a qualified legal professional review agreements before execution.
