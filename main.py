import asyncio
from llama_index.core.agent.workflow import FunctionAgent, AgentStream, ToolCall
from llama_index.core.workflow import Context
from Email import send_email
from PeopleData import people_data_tools
from LLMConfig import get_llm

agent = FunctionAgent(
    tools=[send_email, *people_data_tools],
    llm=get_llm(),
    system_prompt="You are a helpful assistant that can do basic math and send emails",
)

ctx = Context(agent)

async def main():
  while True:
    query = input("> ")

    if query == "exit": break

    responseHandler = agent.run(query, ctx=ctx)
    needsNewline = False
    async for event in responseHandler.stream_events():
        if isinstance(event, AgentStream):
            print(event.delta, end="", flush=True)
            needsNewline = event.delta[-1:] != "\n"
        elif isinstance(event, ToolCall):
            if needsNewline: print()
            print("Tool call: " + event.tool_name + "(" + ", ".join([str(v) for v in event.tool_kwargs.values()]) + ")")
            needsNewline = False
    if needsNewline: print(flush=True)

    response = await responseHandler

# Run the agent
if __name__ == "__main__":
    asyncio.run(main())
