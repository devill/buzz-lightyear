import subprocess

from buzz.consent import ask_consent


class RunCommand:
    description = "Run a shell command (requires user consent)"
    parameters = {
        "command": {
            "type": "string",
            "description": "The shell command to execute",
            "required": True,
        },
    }

    @staticmethod
    def do(command: str) -> tuple[str, str]:
        if not ask_consent(f"Run command: {command}"):
            return "Command execution denied by user", "Denied"

        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )

            output = result.stdout + result.stderr

            if result.returncode != 0:
                error = f"Command failed (exit code {result.returncode})"
                if output:
                    error += f":\n{output}"
                return error, f"Failed (exit {result.returncode})"

            summary = f"Ran: {command[:30]}..." if len(command) > 30 else f"Ran: {command}"
            return output if output else "Command completed (no output)", summary

        except subprocess.TimeoutExpired:
            error = "Command timed out after 30 seconds"
            return error, error
        except Exception as e:
            error = f"Error running command: {e}"
            return error, error
