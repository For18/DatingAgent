import os
import argparse
from enum import Enum
from llama_index.llms.openai_like import OpenAILike

class LLMDefault(Enum):
    MODEL                    = "google/gemma-4-e4b"
    API_BASE                 = "http://localhost:1234/v1"
    API_KEY                  = "lm-studio"
    IS_CHAT_MODEL            = True
    IS_FUNCTION_CALLING      = True
    TEMPERATURE              = 0.7
    REQUEST_TIMEOUT          = 360.0
    CONTEXT_WINDOW           = 8000

class LLMEnvVar(Enum):
    MODEL                    = ("LLM_MODEL",               str)
    API_BASE                 = ("LLM_API_BASE",            str)
    API_KEY                  = ("LLM_API_KEY",             str)
    IS_CHAT_MODEL            = ("LLM_IS_CHAT_MODEL",       lambda v: v.lower() == "true")
    IS_FUNCTION_CALLING      = ("LLM_IS_FUNCTION_CALLING", lambda v: v.lower() == "true")
    TEMPERATURE              = ("LLM_TEMPERATURE",         float)
    REQUEST_TIMEOUT          = ("LLM_REQUEST_TIMEOUT",     float)
    CONTEXT_WINDOW           = ("LLM_CONTEXT_WINDOW",      int)

    @property
    def env_key(self):
        return self.value[0]

    @property
    def cast(self):
        return self.value[1]

_PARAM_NAME: dict[LLMEnvVar, str] = {
    LLMEnvVar.MODEL:              "model",
    LLMEnvVar.API_BASE:           "api_base",
    LLMEnvVar.API_KEY:            "api_key",
    LLMEnvVar.IS_CHAT_MODEL:      "is_chat_model",
    LLMEnvVar.IS_FUNCTION_CALLING:"is_function_calling_model",
    LLMEnvVar.TEMPERATURE:        "temperature",
    LLMEnvVar.REQUEST_TIMEOUT:    "request_timeout",
    LLMEnvVar.CONTEXT_WINDOW:     "context_window",
}

def _parse_flags() -> dict:
    """Parse CLI flags, returning only the ones that were explicitly passed."""
    parser = argparse.ArgumentParser(add_help=False)  # add_help=False so main.py can own --help
    parser.add_argument("--model",              type=str,   default=None)
    parser.add_argument("--api-base",           type=str,   default=None)
    parser.add_argument("--api-key",            type=str,   default=None)
    parser.add_argument("--is-chat-model",      type=lambda v: v.lower() == "true", default=None)
    parser.add_argument("--is-function-calling",type=lambda v: v.lower() == "true", default=None)
    parser.add_argument("--temperature",        type=float, default=None)
    parser.add_argument("--request-timeout",    type=float, default=None)
    parser.add_argument("--context-window",     type=int,   default=None)

    # parse_known_args so unrelated flags in main.py don't cause errors
    args, _ = parser.parse_known_args()

    # argparse converts --api-base -> api_base etc, matches _PARAM_NAME values exactly
    return {k: v for k, v in vars(args).items() if v is not None}

def get_llm(**overrides) -> OpenAILike:
    """
    Returns an OpenAILike LLM instance.
    Priority: keyword args > CLI flags > env vars > defaults

    Env vars:
        LLM_MODEL, LLM_API_BASE, LLM_API_KEY,
        LLM_IS_CHAT_MODEL, LLM_IS_FUNCTION_CALLING,
        LLM_TEMPERATURE, LLM_REQUEST_TIMEOUT, LLM_CONTEXT_WINDOW

    CLI flags:
        --model, --api-base, --api-key, --is-chat-model,
        --is-function-calling, --temperature, --request-timeout, --context-window
    """
    # start from defaults
    config = {_PARAM_NAME[e]: LLMDefault[e.name].value for e in LLMEnvVar}

    # layer env vars
    for e in LLMEnvVar:
        val = os.getenv(e.env_key)
        if val is not None:
            config[_PARAM_NAME[e]] = e.cast(val)

    # layer CLI flags
    config.update(_parse_flags())

    # layer overrides
    config.update(overrides)

    return OpenAILike(**config)
