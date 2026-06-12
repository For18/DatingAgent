import asyncio
from llama_index.core.agent.workflow import FunctionAgent, AgentStream, ToolCall
from llama_index.core.workflow import Context
from Email import send_email
from PeopleData import people_data_tools
from LLMConfig import get_llm
from loguru import logger

def logging_tool(message: str, level: str = "INFO"):
    """
    Use to log process steps and events
    Add the message as the first parameter, the the level ("DEBUG", "INFO", "WARN", "ERROR", "FATAL") as the second parameter
    """
    match level.upper():
        case "DEBUG": logger.debug(message)
        case "INFO":  logger.info(message)
        case "WARN":  logger.warning(message)
        case "ERROR": logger.error(message)
        case "FATAL": logger.critical(message)

logger.remove()
logger.add("logs.log")

agent = FunctionAgent(
    tools=[send_email, logging_tool, *people_data_tools],
    llm=get_llm(),
    system_prompt="""\
    You are a helpful assistant that can can send emails.

    # Logging
    You meticulously logs (with the provided logging_tool) all steps that might result in bugs or require clear information tracking.
    Before you make an actual logging_tool call you first check the message content for sensitive information and then either obscure it or remove it from the message.
    Some sensitive content may still be logged on the condition that its under the logging level of 'debug' as to prevent these being published in production.
    ## Sensitive content examples
    - Emails
    - Phonenumbers
    - Banking details
    - Passwords
    - Api keys
    """,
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
