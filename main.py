import argparse

from buzz.agent import Agent
from buzz.llm import OllamaConnectionError


def parse_args():
    parser = argparse.ArgumentParser(description="Buzz Lightyear - Coding Assistant")
    parser.add_argument(
        "--resume",
        metavar="SESSION_FILE",
        help="Resume a previous session from the given file"
    )
    return parser.parse_args()


def main():
    args = parse_args()

    try:
        if args.resume:
            agent = Agent(resume_from=args.resume)
            print(f"🚀 Resuming session from {args.resume}\n")
        else:
            agent = Agent(sessions_dir=".sessions")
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
