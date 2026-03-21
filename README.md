# Random Prompt Loader

A simple extension for Stable Diffusion WebUI (A1111 / Forge) that loads prompts from individual `.txt` files.

## How it works

Point the extension at a folder containing `.txt` files. Each file holds one prompt.

Two modes:
- **Random** — each generation picks a random file. With batch sizes > 1, each image gets a different random prompt.
- **Run all prompts** — generates one image per `.txt` file, like combinatorial generation. 20 files = 20 images.

## Installation

Copy the `sd-random-prompt-loader` folder into your `extensions/` directory:

```
stable-diffusion-webui-forge/
└── extensions/
    └── sd-random-prompt-loader/
        ├── install.py
        ├── scripts/
        │   └── random_prompt_loader.py
        └── random_prompt_loader/
            ├── __init__.py
            ├── script.py
            └── settings.py
```

Restart the WebUI after installation.

## Setup

1. Go to **Settings > Random Prompt Loader**
2. Set the **Prompts directory** to the folder containing your `.txt` files
3. Click **Apply settings**

## Usage

1. Open the **Random Prompt Loader** accordion in the txt2img or img2img tab
2. Check **Enabled**
3. Choose a mode:
   - **Random** — picks a random prompt file per image
   - **Run all prompts** — one image per file (ignores batch count/size)
4. Choose prompt handling:
   - **Replace prompt** — the loaded prompt replaces whatever is in the prompt field
   - **Append to prompt** — the loaded prompt is appended to your existing prompt
5. Generate as usual

## Prompt file format

Each `.txt` file should contain one prompt. Multi-line files are joined into a single line automatically.

Example file `sunset.txt`:
```
a beautiful sunset over the ocean, golden hour, cinematic lighting, 8k, masterpiece
```

## Metadata

The extension writes into the image metadata:
- `RPL Source` — which prompt file(s) were used
- `RPL Mode` — Random or Run all prompts
