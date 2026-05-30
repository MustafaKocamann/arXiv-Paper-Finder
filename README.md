<div align="center">
  <!-- Banner Header -->
  <img src="https://capsule-render.vercel.app/api?type=waving&color=080808&height=220&section=header&text=arXiv%20Paper%20Finder&fontSize=72&fontColor=C8922A" alt="arXiv Paper Finder Banner" />

  <!-- Animated Tagline -->
  <img src="https://readme-typing-svg.demolab.com?font=IBM+Plex+Mono&size=22&duration=4000&pause=1000&color=C8922A&center=true&vCenter=true&width=600&lines=Automated+Literature+Reviews;Multi-Agent+AI+Pipeline;Powered+by+AutoGen+%2B+Groq+%2B+arXiv" alt="Typing SVG" />

  <!-- Badge Row -->
  <br/>

[![Python 3.13+](https://img.shields.io/badge/Python-3.13%2B-C8922A?style=flat-square&logo=python&logoColor=E0DAD0)](https://www.python.org/)
[![AutoGen v0.7.5](https://img.shields.io/badge/AutoGen-v0.7.5-C8922A?style=flat-square)](https://microsoft.github.io/autogen/)
[![Groq LLaMA 3.3](https://img.shields.io/badge/Groq-LLaMA%203.3%2070B-C8922A?style=flat-square)](https://groq.com/)
[![Streamlit v1.58.0](https://img.shields.io/badge/Streamlit-v1.58.0-C8922A?style=flat-square&logo=streamlit&logoColor=E0DAD0)](https://streamlit.io/)
[![arXiv API](https://img.shields.io/badge/arXiv-API-C8922A?style=flat-square)](https://arxiv.org/)
[![License MIT](https://img.shields.io/badge/License-MIT-C8922A?style=flat-square)](LICENSE)

</div>

---

Orchestrate a highly optimized multi-agent AI pipeline designed to autonomously synthesize academic literature on any scientific topic. By leveraging Microsoft's AutoGen conversational framework and Groq's ultra-low latency LLaMA 3.3 70B model, this system automates the tedious phase of academic research: query refinement, live repository ingestion, and structured synthesis. The result is a clean, markdown-formatted literature review that extracts core problems, contributions, and key takeaways, instantly ready for academic and technical workflows.

---

## Architecture Diagram

```mermaid
flowchart LR
    %% Style classes for matching the amber/dark theme
    classDef user fill:#141210,stroke:#2E2A26,stroke-width:1px,color:#E0DAD0;
    classDef agent fill:#0D0C09,stroke:#C8922A,stroke-width:2px,color:#E0DAD0;
    classDef tool fill:#090C09,stroke:#3A5C32,stroke-width:1px,color:#E0DAD0;
    classDef api fill:#0C0908,stroke:#2A1810,stroke-width:1px,color:#E0DAD0;

    U[User Query]:::user -->|Topic Input| A1[arxiv_search_agent<br/>Researcher Agent]:::agent
    A1 -->|1. Refine Query| T[arxiv_search Tool]:::tool
    T -->|2. Query API| API[arXiv API]:::api
    API -->|3. Return Metadata| T
    T -->|4. Return JSON| A1
    A1 -->|5. Forward raw JSON| A2[summarizer_agent<br/>Summarizer Agent]:::agent
    A2 -->|6. Synthesize Markdown| R[Literature Review]:::user

    subgraph Team [RoundRobinGroupChat]
        A1
        A2
    end
```

---

## Features

- ◈ **Dual-Agent Autonomous Pipeline**: Orchestrates a specialized Researcher Agent and a Summarizer Agent in a conversational loop.
- 🔍 **Dynamic Query Optimization**: Translates user-facing research topics into highly formatted, native arXiv query strings automatically.
- ⚡ **Sub-Second Groq Inference**: Powered by LLaMA 3.3 70B Versatile via the Groq API for rapid context synthesis and zero-delay responses.
- 📑 **Clean Literature Synthesis**: Generates elegant Markdown summaries focusing on standard academic dimensions: the problem, key contribution, and stable paper references.
- 🎛️ **Dieter Rams UI**: Streamlined Streamlit interface styled after minimalism guidelines—featuring dark aesthetic, amber accents, and responsive micro-animations.

---

## Tech Stack

| Tool | Purpose | Version |
| :--- | :--- | :--- |
| **Python** | Runtime Environment | `>=3.13` |
| **AutoGen (AgentChat)** | Orchestrates multi-agent group conversation & execution loop | `>=0.7.5` |
| **Groq API** | Ultra-low latency LLM inference provider | `llama-3.3-70b-versatile` |
| **Streamlit** | Minimalist UI development and reactive frontend | `>=1.58.0` |
| **arXiv Python Library** | Pythonic wrapper for native arXiv API interaction | `>=4.0.0` |
| **python-dotenv** | Secure local environment variable management | `>=1.2.2` |

---

## Project Structure

```text
arxiv-paper-finder/
├── .env.example
├── .gitignore
├── .python-version
├── agent.py
├── app.py
├── check_arxiv.py
├── main.py
├── pyproject.toml
├── requirements.txt
└── uv.lock
```

---

## Installation & Setup

1. Clone the repository and navigate to the project root:
   ```bash
   git clone https://github.com/yourusername/arxiv-paper-finder.git
   cd arxiv-paper-finder
   ```

2. Create and activate a virtual environment:

   Using `uv` (recommended):
   ```bash
   uv venv
   .venv\Scripts\activate
   ```

   Using standard Python `venv` (Windows PowerShell):
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install the dependencies:

   Using `uv`:
   ```bash
   uv pip install -r requirements.txt
   ```

   Using standard `pip`:
   ```bash
   pip install -r requirements.txt
   ```

---

## Configuration

1. Create a `.env` file from the provided template:
   ```bash
   cp .env.example .env
   ```

2. Add your Groq API key:
   ```env
   GROQ_API_KEY=gsk_your_actual_groq_api_key_goes_here
   ```

---

## Usage

### CLI Execution

Launch the pipeline directly from the command line by executing the agent script:
```bash
python agent.py
```

Upon execution, you will be prompted to enter a research topic:
```text
Enter research topic: vision transformers
```

The multi-agent execution output and synthesized literature review will print directly to the terminal standard output.

### Streamlit Interface

For a premium, Dieter Rams-inspired visual workspace complete with live status transitions and formatted Markdown outputs, launch the Streamlit frontend:
```bash
streamlit run app.py
```

Open your web browser and navigate to the local server URL (usually `http://localhost:8501`). Enter a research topic and trigger `Search arXiv →` to view the dual-agent sequence execution in real-time.

---

## Agent Pipeline Detail

- **Conversational Loop**: Orchestrated using AutoGen's `RoundRobinGroupChat` capped at exactly `max_turns=2` for guaranteed deterministic completion and token efficiency.
- **arxiv_search_agent (Researcher)**: Instantiated as an `AssistantAgent` equipped with the `arxiv_search` tool. It accepts raw inputs, generates precise search terms, executes the search tool, and formats paper metadata (`title`, `authors`, `published`, `summary`, `arxiv_url`, `pdf_url`) into an unadorned JSON payload.
- **summarizer_agent (Summarizer)**: Synthesizes the raw paper objects. Using a system message restricting hallucination, it generates a literature review mapping to standard dimensions (Context, Problem, and Contribution) along with stable reference links.

---

## Design Philosophy Note

> **Design Philosophy: Dieter Rams' 10 Principles of Good Design**
>
> Underpinned by minimalist, unobtrusive design: the interface focuses strictly on utility, avoiding decorative noise. It utilizes a restrained color palette (deep grays, absolute black, and dark amber accents) combined with custom monospace typography to prioritize readable text and raw information hierarchy.

---

## Contributing

Contributions are welcome. Please open an issue to discuss architectural changes or submit a pull request directly. Ensure code aligns with Python PEP 8 standards, utilizes type hints, and passes local testing before submission.

---

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.
