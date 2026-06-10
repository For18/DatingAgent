import asyncio
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.workflow import Context
from llama_index.llms.openai_like import OpenAILike
from Email import send_email
from ContactScraper import contact_scraping_tools 

# Define a simple calculator tool
def multiply(a: float, b: float) -> float:
    """Useful for multiplying two numbers."""
    return a * b

llm = OpenAILike(
    model="google/gemma-4-e4b",
    api_base="http://localhost:1234/v1",
    api_key="lm-studio",
    is_chat_model=True,
    is_function_calling_model=True,
    temperature=0.7,
    request_timeout=360.0,
    context_window=8000,
)

# Create an agent workflow with our calculator tool
agent = FunctionAgent(
    tools=[send_email, *contact_scraping_tools],
    llm=llm,
    system_prompt="""\
    You are a helpful assistant.
    You MUST use the scrape_contacts tool to answer any question about finding contact information,
    or the other relevant website contact scraping tool.
    Never answer from memory always call the tool first.
    """,
)

ctx = Context(agent)

async def main():
  while True:
    query = input("> ")

    if query == "exit": break

    response = await agent.run(query, ctx=ctx)
    print(response, '\n')

# Run the agent
if __name__ == "__main__":
    asyncio.run(main())
