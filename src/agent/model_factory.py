from langchain_ollama import ChatOllama
def create_candidate_model(model_name):
    if not model_name or not model_name.strip():
        raise ValueError("The model name cannot be empty.")
    else:
        llm = ChatOllama(model=model_name,temperature=0)
        return llm

def create_judge_model(model_name="llama3.2:latest"):
    if not model_name or not model_name.strip():
        raise ValueError("The model name cannot be empty.")
    else:
        llm = ChatOllama(model=model_name,temperature=0,format="json")
        return llm