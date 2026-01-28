import argparse

from buzz.agent import Agent
from buzz.display import display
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
            display.system(f"🚀 Resuming session from {args.resume}\n")
        else:
            agent = Agent(sessions_dir=".sessions")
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
