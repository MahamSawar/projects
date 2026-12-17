import arxiv
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.agents.loop_agent import LoopAgent
from google.adk.agents.llm_agent import LlmAgent
from google.adk.tools.tool_context import ToolContext

def exit_loop(tool_context: ToolContext) -> dict:
    """Stop the LoopAgent early."""
    tool_context.actions.escalate = True
    return {"status": "stopping loop"}

def arxiv_tool(query: str) -> str:
    """
    Searches the arXiv repository for academic papers matching a query.

    Args:
        query (str): The topic to search for academic papers on.
    """
    try:
        # Create a client to interact with the arXiv API
        client = arxiv.Client()

        # Define the search parameters
        search = arxiv.Search(
            query=query,
            max_results=2,
            sort_by=arxiv.SortCriterion.Relevance
        )
        
        results = []
        # Use the client to execute the search and get the results
        for result in client.results(search):
            results.append(f"Title: {result.title}\nSummary: {result.summary}\nURL: {result.entry_id}")
            
        if not results:
            return f"No academic papers found on arXiv for the query '{query}'."
            
        return "\n---\n".join(results)
    
    except Exception as e:
        return f"An unexpected error occurred while searching arXiv: {e}"
 
def report_writer_tool(content: str, filename: str) -> str:
    """
    Writes the given content to a local file. Appends if the file already exists.

    Args:
        content (str): The text content to write to the file.
        filename (str): The name of the file to save the content in (e.g., 'report.txt').
    """
    try:
        # Use 'a' for append mode. This will create the file if it doesn't exist,
        # or add to the end of it if it does.
        with open(filename, 'a', encoding='utf-8') as f:
            f.write(content + "\n")
        return f"Successfully appended content to {filename}."
    except Exception as e:
        return f"An error occurred while writing to file: {e}"

# Define the arxiv agent

arxiv_agent = LlmAgent(
    name="arxiv_researcher",
    model="gemini-2.5-flash-lite",
    description="Finds academic papers from arXiv.",
    instruction=(
        "You are a specialized agent whose ONLY job is to search arXiv.\n"
        "The user's message may be a report request. Extract the TOPIC.\n"
        "Call arxiv_tool(query=<topic>).\n"
        "If the tool returns papers, call exit_loop() to stop further iterations,\n"
        "then output the papers as your final response.\n"
        "If the tool returns 'No academic papers found', do NOT write a report.\n"
        "Just try again until max_iterations is reached."
    ),
    tools=[arxiv_tool, exit_loop],
    output_key="arxiv_notes",
)

# Define the writer agent

writer_agent = LlmAgent(
    name='report_writer',
    model='gemini-2.5-flash-lite',
    description='An expert at writing content to a file.',
    instruction=(
        "You are a specialized writing agent.\n"
        "Write a short report based on the user's request and the research notes below.\n\n"
        "arXiv notes:\n{arxiv_notes}\n\n"
        "Then save the final report to text file using `report_writer_tool`."
        "The filename should be based on the research topic (e.g., black_holes_report.txt)..\n"
    ),    
    tools=[report_writer_tool]
)

# Define the loop agent

arxiv_loop = LoopAgent(
    name="arxiv_retry_loop",
    sub_agents=[arxiv_agent],
    max_iterations=2,
)

# Define the sequential agent

root_agent = SequentialAgent(
    name="pipeline",
    description="Runs arxiv loop first, then writes the report.",
    sub_agents=[
        arxiv_loop, 
        writer_agent],
)