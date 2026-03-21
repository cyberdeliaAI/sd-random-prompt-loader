# A1111 / Forge entry point

from random_prompt_loader.script import Script  # noqa: F401
import random_prompt_loader.settings  # noqa: F401 - registers settings callbacks

__all__ = ["Script"]
