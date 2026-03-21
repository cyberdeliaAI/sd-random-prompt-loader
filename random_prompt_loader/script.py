"""
Random Prompt Loader - A1111 / Forge Extension
Loads a random prompt from individual .txt files in a folder.

Modes:
  - Random: picks a random .txt file per image
  - Run all: generates one image per .txt file (combinatorial style)

Uses before_process() to inject prompts early, so other extensions
(like dynamic-prompts) don't crash on an empty prompt field.
"""

import logging
import math
import random
from pathlib import Path

import gradio as gr
import modules.scripts as scripts
from modules import shared

logger = logging.getLogger(__name__)

MODE_RANDOM = "Random"
MODE_RUN_ALL = "Run all prompts"
PROMPT_REPLACE = "Replace prompt"
PROMPT_APPEND = "Append to prompt"


def _get_prompts_dir() -> Path | None:
    """Get the prompts directory from settings."""
    prompts_dir = getattr(shared.opts, "rpl_prompts_dir", "")
    if not prompts_dir:
        return None
    path = Path(prompts_dir)
    return path if path.is_dir() else None


def _get_txt_files(prompts_path: Path) -> list[Path]:
    """Get all .txt files from the prompts directory, sorted by name."""
    return sorted(prompts_path.glob("*.txt"))


def _read_prompt_file(filepath: Path) -> str:
    """Read a single prompt file and return its content as one line."""
    try:
        content = filepath.read_text(encoding="utf-8").strip()
        return " ".join(content.splitlines())
    except Exception as e:
        logger.error(f"[RPL] Error reading {filepath.name}: {e}")
        return ""


class Script(scripts.Script):

    def title(self):
        return "Random Prompt Loader"

    def show(self, is_img2img):
        return scripts.AlwaysVisible

    def ui(self, is_img2img):
        with gr.Accordion("Random Prompt Loader", open=False):
            enabled = gr.Checkbox(
                label="Enabled",
                value=False,
            )
            mode = gr.Radio(
                choices=[MODE_RANDOM, MODE_RUN_ALL],
                value=MODE_RANDOM,
                label="Mode",
            )
            prompt_mode = gr.Radio(
                choices=[PROMPT_REPLACE, PROMPT_APPEND],
                value=PROMPT_REPLACE,
                label="Prompt handling",
            )
            status = gr.HTML(
                value=self._build_status_html(),
            )

        return [enabled, mode, prompt_mode]

    def _build_status_html(self) -> str:
        prompts_path = _get_prompts_dir()
        if prompts_path is None:
            directory = getattr(shared.opts, "rpl_prompts_dir", "")
            if not directory:
                return (
                    "<p style='font-size:0.85em; opacity:0.7;'>"
                    "&#9888; No prompts directory configured. "
                    "Set it in <b>Settings &gt; Random Prompt Loader</b>.</p>"
                )
            return (
                "<p style='font-size:0.85em; color:#d66;'>"
                f"&#9888; Directory not found: {directory}</p>"
            )

        count = len(_get_txt_files(prompts_path))
        return (
            f"<p style='font-size:0.85em; opacity:0.7;'>"
            f"&#10003; {count} prompt file(s) found in: {prompts_path}</p>"
        )

    def before_process(self, p, enabled, mode, prompt_mode):
        """
        Runs before all scripts' process() calls.
        Sets p.prompt early so other extensions (e.g. dynamic-prompts)
        don't crash on an empty prompt field.
        In 'Run all' mode, also adjusts n_iter to match the number of files.
        """
        if not enabled:
            return

        prompts_path = _get_prompts_dir()
        if prompts_path is None:
            return

        txt_files = _get_txt_files(prompts_path)
        if not txt_files:
            return

        is_run_all = mode == MODE_RUN_ALL
        should_append = prompt_mode == PROMPT_APPEND

        # Save the original prompt for append mode
        self._original_prompt = p.prompt

        if is_run_all:
            # Override iteration count: one image per file
            num_files = len(txt_files)
            p.batch_size = 1
            p.n_iter = num_files
            logger.info(f"[RPL] Run all: {num_files} prompt files → {num_files} images")

        # Set a valid base prompt so other extensions don't see an empty field
        first_prompt = _read_prompt_file(txt_files[0])
        if should_append and p.prompt.strip():
            p.prompt = f"{p.prompt.strip()}, {first_prompt}"
        else:
            p.prompt = first_prompt

    def process(self, p, enabled, mode, prompt_mode):
        """
        Runs after all before_process() calls.
        Sets per-image prompts for both random and run-all modes.
        """
        if not enabled:
            return p

        prompts_path = _get_prompts_dir()
        if prompts_path is None:
            logger.warning("[RPL] No valid prompts directory. Check Settings.")
            return p

        txt_files = _get_txt_files(prompts_path)
        if not txt_files:
            logger.warning(f"[RPL] No .txt files found in: {prompts_path}")
            return p

        should_log = getattr(shared.opts, "rpl_log_filename", True)
        should_append = prompt_mode == PROMPT_APPEND
        is_run_all = mode == MODE_RUN_ALL
        original_prompt = getattr(self, "_original_prompt", "")

        if is_run_all:
            num_images = len(txt_files)
            file_list = txt_files
        else:
            num_images = p.n_iter * p.batch_size
            file_list = [random.choice(txt_files) for _ in range(num_images)]

        # Build prompt list
        new_prompts = []
        chosen_files = []

        for i, chosen_file in enumerate(file_list):
            prompt_text = _read_prompt_file(chosen_file)
            chosen_files.append(chosen_file.stem)

            if should_append and original_prompt.strip():
                prompt_text = f"{original_prompt.strip()}, {prompt_text}"

            new_prompts.append(prompt_text)

            if should_log:
                logger.info(
                    f"[RPL] Image {i + 1}/{num_images}: {chosen_file.name}"
                )

        # Apply prompts
        p.all_prompts = new_prompts

        if is_run_all:
            # Adjust iterations and ensure seeds list matches
            p.n_iter = math.ceil(num_images / p.batch_size)
            seed = int(p.seed)
            subseed = int(p.subseed)
            p.all_seeds = [seed + i for i in range(num_images)]
            p.all_subseeds = [subseed + i for i in range(num_images)]

        # Store source info in image metadata
        unique_sources = list(dict.fromkeys(chosen_files))
        p.extra_generation_params["RPL Source"] = ", ".join(unique_sources)[:200]
        p.extra_generation_params["RPL Mode"] = mode

        return p
