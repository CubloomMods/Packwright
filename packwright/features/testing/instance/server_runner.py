import os
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from packwright.features.testing.instance.game_instance import GameInstance


@dataclass
class ServerRunner:
    """Starts the dedicated server, types the scripted console commands, then stops it. Only ever stops the process it started."""

    instance: GameInstance  # the server folder to run in
    java_command: list = field(default_factory=list)  # the command that starts the server
    stop_delay: float = 5.0  # seconds to wait after the last command before stopping
    shutdown_timeout: float = 300.0  # seconds the server gets to close before it is killed

    @classmethod
    def for_neoforge(cls, instance: GameInstance, loader_version: str) -> ServerRunner:
        """A runner that starts a NeoForge server with its own start files."""
        args = 'win_args.txt' if os.name == 'nt' else 'unix_args.txt'
        return cls(
            instance,
            ['java', '@user_jvm_args.txt', '@libraries/net/neoforged/neoforge/%s/%s' % (loader_version, args), 'nogui'],
        )

    def run(self, commands: list[tuple[float, str]], log_path: Path) -> int:
        """Run the server, send the commands and stop it."""
        self.instance.ensure_stopped()
        server_dir = self.instance.layout.server_dir
        with open(log_path, 'w', encoding='utf-8') as log:
            process = subprocess.Popen(
                self.java_command,
                cwd=server_dir,
                stdin=subprocess.PIPE,
                stdout=log,
                stderr=subprocess.STDOUT,
                text=True,
            )
            try:
                for delay, command in commands:
                    time.sleep(delay)
                    self._send(process, command)
                time.sleep(self.stop_delay)
                self._send(process, 'stop')
                assert process.stdin is not None
                process.stdin.close()
                return process.wait(timeout=self.shutdown_timeout)
            except subprocess.TimeoutExpired, BrokenPipeError:
                process.kill()
                raise
            finally:
                if process.poll() is None:
                    process.kill()

    @staticmethod
    def _send(process: subprocess.Popen, command: str) -> None:
        """Types one command into the server's console."""
        assert process.stdin is not None
        process.stdin.write(command + '\n')
        process.stdin.flush()
