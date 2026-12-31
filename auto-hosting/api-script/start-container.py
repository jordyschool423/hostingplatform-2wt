import subprocess
from pathlib import Path
from datetime import datetime

def start_containers():
    compose_dir = Path("path/waar/docker/files/zitten")                #hier het path invullen waar de docker en compose file staan
    log_path = compose_dir / "log.txt"

    with open(log_path, "a") as log:
        log.write(f"\n[{datetime.now()}] Starting containers\n")
        log.flush()

        result = subprocess.run(
            ["docker", "compose", "up", "-d"],
            cwd=compose_dir,                                    
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True
        )

        log.write(f"[{datetime.now()}] Exit code: {result.returncode}\n")

    return result.returncode


status = start_containers()
print(status)