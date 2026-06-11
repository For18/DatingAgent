import asyncio
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.workflow import Context
from llama_index.llms.openai_like import OpenAILike
from httpx import ReadTimeout, ConnectTimeout, TimeoutException
from Email import send_email
from ContactScraper import contact_scraping_tools 
from LLMConfig import get_llm

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2

# llm = OpenAILike(
#     model="google/gemma-4-e4b",
#     api_base="http://localhost:1234/v1",
#     api_key="lm-studio",
#     is_chat_model=True,
#     is_function_calling_model=True,
#     temperature=0.7,
#     request_timeout=360.0,
#     context_window=8000,
# )

agent = FunctionAgent(
    tools=[send_email, *contact_scraping_tools],
    llm=get_llm(),
    system_prompt="""\
    You are a helpful assistant.
    You MUST use the scrape_contacts tool to answer any question about finding contact information,
    or the other relevant website contact scraping tool.
    Never answer from memory always call the tool first.
    """,
)

ctx = Context(agent)

async def run_with_retry(query: str) -> str | None:
    """Run the agent with automatic retries on timeout. Returns None if all retries fail."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return await agent.run(query, ctx=ctx)
        except (ReadTimeout, ConnectTimeout, TimeoutException) as e:
            if attempt < MAX_RETRIES:
                print(f"Timeout on attempt {attempt}/{MAX_RETRIES}, retrying in {RETRY_DELAY_SECONDS}s...")
                await asyncio.sleep(RETRY_DELAY_SECONDS)
            else:
                print(f"Failed after {MAX_RETRIES} attempts: {type(e).__name__}")
                return None
        except Exception as e:
            print(f"Unexpected error: {type(e).__name__}: {e}")
            return None

async def main():
    while True:
        query = input("> ")
        if query == "exit": break
        response = await run_with_retry(query)
        if response is None:
            print("Could not get a response, please try again.\n")
        else:
            print(response, '\n')

# Run the agent
if __name__ == "__main__":
    asyncio.run(main())
