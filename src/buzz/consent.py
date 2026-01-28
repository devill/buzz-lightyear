def ask_consent(prompt: str) -> bool:
    response = input(f"{prompt} [y/N] ")
    return response.lower() == "y"
