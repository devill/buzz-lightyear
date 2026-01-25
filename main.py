from buzz.agent import Agent
from buzz.llm import OllamaConnectionError


def main():
    try:
        agent = Agent()
        print("🚀 Buzz Lightyear ready! Type 'exit' to quit.\n")

        while True:
            user_input = input("You: ").strip()
            if user_input.lower() in ("exit", "quit"):
                break
            if user_input:
                print(f"Buzz: {agent.run(user_input)}\n")

    except KeyboardInterrupt:
        print("\n")
    except OllamaConnectionError as e:
        print(f"Error: {e}")
        return 1

    print("To infinity and beyond! 👋")
    return 0


if __name__ == "__main__":
    exit(main())
