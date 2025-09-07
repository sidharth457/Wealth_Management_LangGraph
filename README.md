# Wealth Management — Hyper-Personalized Report Agent

Professional multi-agent system that analyzes client financial data and generates a hyper-personalized wealth management report in Markdown format.

This project wires together a small agent graph to: parse CSV client data, perform financial analysis and risk assessment, recommend tax and portfolio optimizations, and synthesize a final client-facing report.

Key goals:
- Produce clear, actionable recommendations tailored to individual clients.
- Keep outputs reproducible and auditable (Markdown + artifacts in `output/`).

Table of Contents
- [Features](#features)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Development & Contributing](#development--contributing)
- [License & Credits](#license--credits)
- [Contact](#contact)

## Features

- Multi-step agent pipeline (parsing, analysis, risk scoring, tax/optimization suggestions, report synthesis).
- Accepts CSV input and produces a human-readable Markdown wealth report at `output/wealth_report.md`.
- Optional Streamlit UI for interactive exploration and on-demand report generation.

## Quick Start

1. Create a Python virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Generate a report from the command line:

```powershell
python main.py
```

The generated report will be saved to `output/wealth_report.md`.

## Usage

- Command-line: run `python main.py` to process the default CSV in the project root and produce a report.
- Streamlit UI: launch the interactive interface with:

```powershell
streamlit run streamlit_app.py
```

Open the URL shown by Streamlit (typically `http://localhost:8501`) to use the web interface.

## Project Structure

```
.
├── app/                      # Agent graph, processing modules
│   ├── __init__.py
│   └── graph.py
├── data/                     # Example input CSVs
│   └── sample_client_data.csv
├── output/                   # Generated reports (Markdown)
│   └── wealth_report.md
├── main.py                   # CLI entry point
├── streamlit_app.py          # Optional interactive UI
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## Configuration

- API keys and sensitive settings (if required) should be stored in a `.env` file or in environment variables. Do not commit secrets to the repo.

Example `.env` format:

```
OPENAI_API_KEY=sk-...
OTHER_API_KEY=...
```

## Development & Contributing

- Create a feature branch for changes: `git checkout -b feat/your-feature`
- Run and test locally. Keep changes small and well documented.
- Open a pull request against `main` and include a description of the change and any required steps to test.

## License & Credits

Add a LICENSE file to the repository if you wish to specify a license. This project was inspired by agent-based report generation patterns and leverages open-source tools.

## Contact

For questions or collaboration, please open an issue in this repository or contact the maintainer listed on the GitHub profile.

---

Generated README — updated to be clearer, more professional, and easier for new contributors to use.
