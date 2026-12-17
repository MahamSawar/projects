# MCP Examples

Example servers and clients for the [Model Context Protocol (MCP)](https://modelcontextprotocol.io/), a standard way to connect language models to tools and data. Every example uses Gemini as the model.

In each one, the client starts its servers automatically and talks to them over standard input/output.

## The examples

| Folder | Framework | What it shows |
|---|---|---|
| `langchain/single-server-mcp/simple` | LangGraph | An agent using one weather tool |
| `langchain/single-server-mcp/prompts` | LangGraph | Adds a reusable prompt that compares two cities' weather |
| `langchain/single-server-mcp/resources` | LangGraph | Adds a resource, `delivery_log.txt`, that you can load into the chat |
| `langchain/multi-server-mcp/simple` | LangGraph | One agent using a weather server and a to-do list server |
| `langchain/multi-server-mcp/prompts` | LangGraph | Prompts from both servers, including a trip planner that saves tasks |
| `langchain/multi-server-mcp/resources` | LangGraph | Resources from both servers: a delivery log and meeting notes |
| `langchain/rag-using-mcp` | LangGraph, Chroma | Answers questions about a document you load |
| `llamaindex/weather-server` | LlamaIndex | The weather example with a ReAct agent |
| `multimodal-mcp-gradio` | LangGraph, Gradio | A web app that describes an image and researches it on Wikipedia |

MCP servers can offer three things, and these examples cover all of them:

- **Tools:** functions the model can call, such as `get_weather`
- **Prompts:** ready-made instructions that the user picks
- **Resources:** data that the user loads, such as a file

## Setup

```bash
git clone https://github.com/MahamSawar/projects.git
cd projects/mcp
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
```

**For the LangGraph and Gradio examples:**

```bash
pip install "mcp<2" "langchain<1" "langchain-mcp-adapters<0.2" "gradio<6" \
  langgraph langchain-community langchain-chroma langchain-google-genai \
  google-genai wikipedia requests
```

**For the LlamaIndex example** (use a separate virtual environment):

```bash
pip install "mcp<2" llama-index-core llama-index-llms-google-genai \
  llama-index-tools-mcp requests
```

The version limits matter: this code uses imports that were removed in MCP 2.

### API keys

Replace `{{Your API key here}}` in the files of the example you want to run. Don't commit your real keys.

| Key | Where it goes |
|---|---|
| [Google Gemini](https://aistudio.google.com/apikey) | Every `mcp_client.py`, plus `rag_server.py` (two places) and `visual_analysis_server.py` |
| [OpenWeatherMap](https://openweathermap.org/api) | `weather_server.py`, or `mcp_server.py` in the simple and LlamaIndex examples |

### Update the models

Some Gemini models in this code have been [shut down](https://ai.google.dev/gemini-api/docs/deprecations), so change them before running:

| Model in the code | Where | Change to |
|---|---|---|
| `gemini-2.0-flash` | LangGraph and Gradio clients | `gemini-2.5-flash` if your account has access, otherwise a newer Flash model |
| `models/embedding-001` | `rag_server.py` (two places) | `models/gemini-embedding-001` |
| `model_name="gemini-1.5-flash"` | LlamaIndex client | `model="<current model>"` (the parameter is `model`, not `model_name`) |

Newer Gemini models may also need newer library versions than the ones above.

## Run an example

Run each client from inside its own folder, because it looks for its server files there:

```bash
cd langchain/single-server-mcp/simple
python mcp_client.py
```

Ask something like `What is the weather in London?`. Type `q` to quit.

### Prompts

| Action | Single server | Multiple servers |
|---|---|---|
| List | `/prompts` | `/prompts` |
| Use | `/prompt compare_weather_prompt "London" "Paris"` | `/prompt tasks plan_trip_prompt "Japan" "3"` |

### Resources

| Action | Single server | Multiple servers |
|---|---|---|
| List | `/resources` | `/resources` |
| Load | `/resource file://delivery_log` | `/resource tasks file://meeting_notes` |

After loading a resource, say what to do with it, or press Enter to keep it as context.

### Document questions (RAG)

In `langchain/rag-using-mcp`, load the sample handbook and then ask about it:

```
ingest_document employee_handbook.txt
How do I apply for annual leave?
```

The document is split into chunks and stored in a local Chroma database, `rag_chroma_db`.

### Image research app

In `multimodal-mcp-gradio`, run `python mcp_client.py` and open http://localhost:7860.

**Known issue:** image descriptions currently fail, because `visual_analysis_server.py` creates the Gemini client incorrectly. In `get_image_description`, replace the `model = ...` and `response = ...` lines with:

```python
client = genai.Client(api_key="{{Your API key here}}")
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[image_part, prompt_text],
)
```
