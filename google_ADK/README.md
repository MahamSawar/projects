# Research Assistant with Google ADK

One research assistant, built several ways with Google's [Agent Development Kit (ADK)](https://google.github.io/adk-docs/) and Gemini. You give it a topic, it gathers information, and it saves a short report to a text file.

Each folder uses a different agent design, so you can compare them side by side.

## The examples

| Folder | Design | Sources | How it works |
|---|---|---|---|
| `single_agent_system` | One agent | Wikipedia, arXiv, Google Search | A single agent has every tool and follows step-by-step instructions |
| `multi-agent_system` | Controller and specialists | Wikipedia, arXiv, Google Search | A controller calls specialist agents as tools, then combines their results |
| `sequential_orchestration` | `SequentialAgent` | Wikipedia | Research runs first, then writing, always in that order |
| `parallel_orchestration` | `ParallelAgent` inside a `SequentialAgent` | Wikipedia, arXiv | Both researchers run at the same time, then the writer runs |
| `loop_orchestration` | `LoopAgent` inside a `SequentialAgent` | arXiv | The arXiv search is tried up to 2 times and stops early once papers are found, then the writer runs |
| `evaluation` | Same agent as `multi-agent_system` | Wikipedia, arXiv, Google Search | Adds a test case and scoring rules for `adk eval` |

### Workflows

```mermaid
flowchart LR
    subgraph Sequential
        S1[Wikipedia researcher] --> S2[Report writer]
    end
    subgraph Parallel
        P1[Wikipedia researcher] --> P3[Report writer]
        P2[arXiv researcher] --> P3
    end
    subgraph Loop
        L1[arXiv researcher] -->|no papers, retry| L1
        L1 -->|papers found or 2 tries used| L2[Report writer]
    end
```

In these three workflows, each researcher saves its findings to shared session state with `output_key` (for example, `wikipedia_notes`), and the writer reads them from there.

## Setup

You need Python 3 and a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).

1. Clone the repo and install the packages:

   ```bash
   git clone https://github.com/MahamSawar/projects.git
   cd projects/google_ADK
   python3 -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install "google-adk[eval]" wikipedia arxiv
   ```

2. Create a file named `.env` in the `google_ADK` folder:

   ```
   GOOGLE_GENAI_USE_VERTEXAI=FALSE
   GOOGLE_API_KEY=your_api_key_here
   ```

   ADK looks in parent folders for `.env`, so this one file covers every example. It is listed in `.gitignore`; never commit it.

The agents were checked to load with Python 3.13 and `google-adk` 2.16.1.

The agents use Gemini 2.5 models, which Google now [limits to accounts that have used them before](https://ai.google.dev/gemini-api/docs/deprecations). If you get a model error, change `model` in `agent.py` to a newer one.

## Run an example

Run these from the `google_ADK` folder.

**In the browser:**

```bash
adk web single_agent_system
```

Open the address it prints, choose `the_research_assistant`, and enter a request such as `Write a report on black holes`.

**In the terminal:**

```bash
adk run single_agent_system/the_research_assistant
```

To try another design, replace `single_agent_system` with its folder name.

Reports are saved in the folder you ran the command from. The single agent always uses `report.txt`; the others are told to name the file after the topic, such as `black_holes_report.txt`. If the file already exists, the new report is added to the end.

## Evaluate the multi-agent system

```bash
adk eval evaluation/the_research_assistant \
  evaluation/the_research_assistant/research_assistant_eval_set_v1.evalset.json \
  --config_file_path evaluation/the_research_assistant/eval_config.json \
  --print_detailed_results
```

The test asks for a report on climate change and scores three things:

| Metric | What it checks |
|---|---|
| `tool_trajectory_avg_score` | All three research agents were called with the expected request, in any order |
| `rubric_based_final_response_quality_v1` | The final reply confirms that the report was saved to a file |
| `hallucinations_v1` | The reply is supported by the information the agent gathered |

Every threshold is `1.0`, so any miss fails the test. Model output varies between runs, so results can too.

## Project structure

Every example has the same layout:

```
<example>/
└── the_research_assistant/
    ├── __init__.py
    └── agent.py        # tools, agents and root_agent
```

`evaluation` also contains the test set and `eval_config.json`.
