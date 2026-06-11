import asyncio
from llama_index.core.agent.workflow import FunctionAgent
from llama_index.core.workflow import Context
from Email import send_email
from LLMConfig import get_llm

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
