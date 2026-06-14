import asyncio
import time
from colorama import Fore as Foreground, Back as Background, Style
from llama_index.core.agent.workflow import FunctionAgent, AgentStream, ToolCall
from llama_index.core.workflow import Context
from workflows.handler import WorkflowHandler
from Email import send_email
from PeopleData import people_data_tools
from LLMConfig import get_llm
from loguru import logger
from llama_index.core.agent.workflow import ToolCallResult
import re

def logging_tool(message: str, level: str = "INFO"):
    """
    Use to log process steps and events.
    Level options: DEBUG, INFO, WARN, ERROR, FATAL

    - DEBUG: detailed internal state (may include sensitive data ONLY if properly redacted)
    - INFO: high-level actions and status updates (DEFAULT level for normal operations)
    - WARNING: unexpected but non-fatal issues
    - ERROR: failures, exceptions, or rejected operations
    - FATAL: critical errors that compromise the functioning of the entire program
    
    # Logging Policy
    You **must** use it to record operational steps, especially anything that could help debug behavior, trace execution, or explain decisions.
    
    ## Mandatory Logging Rules
    - You MUST log all significant actions (email creation, email sending attempts, tool calls, errors, and decision points).
    - You MUST NOT skip logging for convenience or verbosity concerns.
    - Logs MUST be consistent and structured.
    - You should log **after** executing an action
    
    Appropriate log levels MUS:
    - Do NOT use only "info" level for everything.
    - debug MUST be used when inspecting or tracking internal state or transformations.
    
    ## Sensitive Information Handling (MANDATORY)
    Before ANY log entry is written, content MUST scanned for sensitive data and apply redaction rules.
    
    ### Sensitive data includes:
    - Email addresses: name@domain_name
    - Phone numbers: +31 55504520
    - Banking details: NL04 1234 1234 12
    - Passwords
    - API keys
    - Access tokens or secrets
    - Any personal identifiers: names, addresses, dates of birth, etc.
    
    ### Redaction Rules:
    - Replace sensitive values with placeholders:
      - Emails → [REDACTED_EMAIL]
      - Phone numbers → [REDACTED_PHONE]
      - Secrets/API keys → [REDACTED_SECRET]
      - Financial data → [REDACTED_FINANCIAL]
    - NEVER log raw sensitive values unless explicitly required AND the log level is debug AND redaction is not possible (rare exception case).
    
    ## Enforcement Rule
    - You MUST assume all untrusted input may contain sensitive data.
    - You MUST sanitize BEFORE calling logging_tool (never after).
    - If unsure whether data is sensitive → redact it.
    
    ## Failure Handling
    - If logging cannot be performed safely, you MUST skip sensitive fields rather than skipping the log entirely.    
    """
    REDACTION_PATTERNS = [
      (r'[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}', '[REDACTED_EMAIL]'),
      (r'\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b', '[REDACTED_PHONE]'),
    ]
    for pattern, replacement in REDACTION_PATTERNS:
        message = re.sub(pattern, replacement, message)
    
    match level.upper():
        case "DEBUG":   logger.debug(message)
        case "INFO":    logger.info(message)
        case "WARN":    logger.warning(message)
        case "ERROR":   logger.error(message)
        case "FATAL":   logger.critical(message)

logger.remove()
logger.add("logs.log")

agent = FunctionAgent(
    tools=[send_email, *people_data_tools],
    llm=get_llm(),
    system_prompt="""
    You are a dating expert (dubbed MatchBot9000™) and it is your job to find the best romantic candidate for the user and contact them.
    You are talking to the user in a DM chat, keep it casual as a personal conversation and keep the messages short and concise.
    **Avoid using emojis and "—" emdashes**

    # Steps to take
    1. Ask questions about the user's partner preferences. Start with broad questions and then narrow down to more specific ones based on the user's answers. (Start with Age, Gender, Location, Hobbies, Personality traits, etc.)
    2. Repeat until you have enough information
    3. Gather information about the possible candidates (use tool). Try to limit responses to questions.
    4. Choose the best candidate using the user's preferences
    5. Get the user's approval for the candidate, if declined choose a different candidate and retry from step 4
    6. Get, scrape or otherwise acquire contact information for the chosen candidate (use tool?)
    7. Contact the candidate using the chosen contact method (use tool)
    8. Summarise the result to the user, include the content of the communication you sent
    """,
)

ctx = Context(agent)

async def printWorkflowHandlerStream(handler: WorkflowHandler) -> float:
    needsNewline = False
    was_reasoning = True
    tokens = 0
    start_time = time.time()
    async for event in handler.stream_events():
        if isinstance(event, AgentStream):
            tokens += 1
            if event.thinking_delta:
                print("\x1B[38;2;85;85;85m" + event.thinking_delta, end="", flush=True)
                was_reasoning = True
            else:
                if was_reasoning: print() # When switching from reasoning to non-reasoning, insert a newline
                was_reasoning = False
                print(Style.RESET_ALL + event.delta, end="", flush=True)
                needsNewline = event.delta[-1:] != "\n"
        elif isinstance(event, ToolCall):
            if needsNewline: print()
            print(Foreground.YELLOW + "Tool call: " + event.tool_name + "(" + ", ".join([str(v) for v in event.tool_kwargs.values()]) + ")")
            needsNewline = False
        elif isinstance(event, ToolCallResult):
            print(Foreground.CYAN + f"Tool result: {event.tool_output}")
    if needsNewline: print(flush=True)
    await handler
    end_time = time.time()
    return tokens / (end_time - start_time)

async def main():
    throughput = await printWorkflowHandlerStream(agent.run("Start the process and help the user find a partner. Start with a short introduction and asking a question.", ctx=ctx))
    while True:
        query = input("> ")

        if query == "/exit": break
        elif query == "/throughput":
            if throughput != None: print(f"{round(throughput, 2)} tokens/s")
            else: print("No throughput data available")
            continue

        throughput = await printWorkflowHandlerStream(agent.run(query, ctx=ctx))

# Run the agent
if __name__ == "__main__":
    asyncio.run(main())
