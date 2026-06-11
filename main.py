import asyncio
from llama_index.core.agent.workflow import FunctionAgent, AgentStream, ToolCall
from llama_index.core.workflow import Context
from llama_index.core.base.llms.types import ChatMessage, MessageRole
from llama_index.llms.openai_like import OpenAILike
from Email import send_email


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
    tools=[send_email],
    llm=llm,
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
