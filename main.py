import asyncio
from llama_index.core.agent.workflow import FunctionAgent, AgentStream, ToolCall
from llama_index.core.workflow import Context
from Email import send_email
from PeopleData import people_data_tools
from LLMConfig import get_llm
from loguru import logger
from enum import Enum

class LoggingLevel(Enum):
    DEBUG = 0
    INFO  = 1
    WARN  = 2
    ERROR = 3
    FATAL = 4

def logging_tool(message: str, level: LoggingLevel = LoggingLevel.INFO):
    """
    Use to log process steps and events
    Add the message as the first parameter and the level (DEBUG: 0, INFO: 1, WARN: 2, ERROR: 3, FATAL: 4) as the second parameter
    """
    match level.upper():
        case LoggingLevel.DEBUG: logger.debug(message)
        case LoggingLevel.INFO:  logger.info(message)
        case LoggingLevel.WARN:  logger.warning(message)
        case LoggingLevel.ERROR: logger.error(message)
        case LoggingLevel.FATAL: logger.critical(message)

logger.add("logs.log")

agent = FunctionAgent(
    tools=[send_email, logging_tool, *people_data_tools],
    llm=get_llm(),
    system_prompt="You are a helpful assistant that can do basic math, send emails and log",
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
