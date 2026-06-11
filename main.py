import asyncio
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.workflow import Context
from llama_index.core.base.llms.types import ChatMessage, MessageRole
from llama_index.llms.openai_like import OpenAILike
from Email import send_email
from LLMConfig import get_llm

# Define a simple calculator tool
def multiply(a: float, b: float) -> float:
    """Useful for multiplying two numbers."""
    return a * b

# Create an agent workflow with our calculator tool
agent = FunctionAgent(
    tools=[send_email],
    llm=get_llm(),
    system_prompt="You are a helpful assistant that can do basic math and send emails",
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
