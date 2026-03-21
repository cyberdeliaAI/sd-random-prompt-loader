from modules import shared
from modules import script_callbacks


def on_ui_settings():
    section = "random_prompt_loader", "Random Prompt Loader"

    shared.opts.add_option(
        key="rpl_prompts_dir",
        info=shared.OptionInfo(
            "",
            label="Prompts directory: Path to folder containing .txt prompt files",
            section=section,
        ),
    )

    shared.opts.add_option(
        key="rpl_log_filename",
        info=shared.OptionInfo(
            True,
            label="Log selected filename: Write the chosen .txt filename to the console",
            section=section,
        ),
    )


script_callbacks.on_ui_settings(on_ui_settings)
