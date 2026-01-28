from buzz.agent import Agent
from buzz.display import display
from buzz.llm import OllamaConnectionError


def main():
    try:
        agent = Agent()
        display.system("🚀 Buzz Lightyear ready! Type 'exit' to quit.\n")

        while True:
            display.user_prompt()
            user_input = input().strip()
            if user_input.lower() in ("exit", "quit"):
                break
            if user_input:
                response = agent.run(user_input)
                if response:
                    display.assistant_prompt(response)

    except KeyboardInterrupt:
        display.system("\n")
    except OllamaConnectionError as e:
        display.error(str(e))
        return 1

    display.system("To infinity and beyond! 👋")
    return 0


if __name__ == "__main__":
    exit(main())
