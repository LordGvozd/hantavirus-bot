from pathlib import Path
import dotenv

import os
from typing import Final

dotenv.load_dotenv()

BOT_TOKEN: Final[str] = os.environ.get("BOT_TOKEN", "")
USERS_FILE: Final[Path] = Path(os.environ.get("USERS_FILE", "./users.json"))
VIRUS_FILE: Final[Path] = Path(os.environ.get("VIRUS_FILE", "./virus.json"))
PROXY: Final[str | None] = os.environ.get("PROXY", None)


print(f"started with: {BOT_TOKEN=}, {USERS_FILE=}, {VIRUS_FILE=}")
