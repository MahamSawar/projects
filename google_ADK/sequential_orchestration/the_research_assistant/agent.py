import wikipedia
from google.adk.agents.sequential_agent import SequentialAgent
from google.adk.agents.llm_agent import LlmAgent

def wikipedia_tool(query: str) -> str:
    """
    Searches Wikipedia for a given query and returns a summary of the top result.

    Args:
        query (str): The search term to look up on Wikipedia.
    """
    try:
        # The summary method automatically finds the best-matching page
        # and returns a summary of it.
        summary = wikipedia.summary(query)
        return summary
    except wikipedia.exceptions.DisambiguationError as e:
        # Handle cases where a query is ambiguous (e.g., "Java")
        return f"The query '{query}' is ambiguous. Please be more specific. Options: {e.options[:3]}"
    except wikipedia.exceptions.PageError:
        # Handle cases where the page does not exist
        return f"Sorry, I could not find a Wikipedia page for '{query}'."
    except Exception as e:
        return f"An unexpected error occurred while searching Wikipedia: {e}"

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

# Define the wikipedia agent

wikipedia_agent = LlmAgent(
    name='wikipedia_researcher',
    model='gemini-2.5-flash-lite',
    description='An expert at finding and summarizing information from Wikipedia.',
    instruction='You are a specialized agent and your only task is to extract the research TOPIC from the request and use the `wikipedia_tool` to find relevant information.',
    tools=[wikipedia_tool],
    output_key="wikipedia_notes"
)

# Define the writer agent

writer_agent = LlmAgent(
    name='report_writer',
    model='gemini-2.5-flash-lite',
    description='An expert at writing content to a file.',
    instruction=(
        "You are a specialized writing agent.\n"
        "Write a short report based on the user's request and the research notes below.\n\n"
        "Wikipedia notes:\n{wikipedia_notes}\n\n"
        "Then save the final report to text file using `report_writer_tool`."
        "The filename should be based on the research topic (e.g., black_holes_report.txt)..\n"
    ),    
    tools=[report_writer_tool]
)

# Define the sequential agent

root_agent = SequentialAgent(
    name="research_pipeline",
    description="Runs the research assistant steps in a fixed order.",
    sub_agents=[
        wikipedia_agent,
        writer_agent
    ],
)