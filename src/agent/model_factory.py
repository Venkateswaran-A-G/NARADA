from contextlib import contextmanager
from contextvars import ContextVar
import os

from langchain_ollama import ChatOllama
from src.models.hosted import create_hosted_adapter


_candidate_config: ContextVar[tuple[str, str | None]] = ContextVar(
    "candidate_config", default=("ollama", None)
)


@contextmanager
def candidate_model_config(provider="ollama", base_url=None):
    token = _candidate_config.set((provider, base_url))
    try:
        yield
    finally:
        _candidate_config.reset(token)


def _hosted_api_key():
    key = os.environ.get("NARADA_HOSTED_API_KEY")
    if isinstance(key, str) and key.strip():
        return key
    try:
        import streamlit as st

        key = st.session_state.get("NARADA_HOSTED_API_KEY")
    except Exception:
        key = None
    if not isinstance(key, str) or not key.strip():
        raise ValueError("no API key set: export NARADA_HOSTED_API_KEY")
    return key


def create_candidate_model(model_name, provider=None, base_url=None):
    selected_provider, selected_base_url = _candidate_config.get()
    provider = selected_provider if provider is None else provider
    base_url = selected_base_url if base_url is None else base_url
    if not model_name or not model_name.strip():
        raise ValueError("The model name cannot be empty.")
    if provider == "hosted":
        from src.models.registry import register_hosted

        register_hosted(model_name)
        return create_hosted_adapter(
            base_url=base_url,
            model_name=model_name,
            api_key=_hosted_api_key(),
        )
    if provider != "ollama":
        raise ValueError("provider must be ollama or hosted")
    return ChatOllama(model=model_name, temperature=0)


def create_judge_model(model_name="llama3.2:latest"):
    if not model_name or not model_name.strip():
        raise ValueError("The model name cannot be empty.")
    return ChatOllama(model=model_name, temperature=0, format="json")
