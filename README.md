# KDX Wildcard Studio

**One ComfyUI node that runs your whole library of wildcard prompt templates.** Pick what is on, set how many images
each template makes, press Run. No mute groups, no chains of switch nodes.

![The gallery: every image sorted by the template that made it](docs/images/gallery.webp)

[Install](#install) · [First use](#first-use) · [Features](#features) · [Example workflows](#example-workflows) ·
[Documentation](#documentation)

## Install

**ComfyUI-Manager:** search for **KDX Wildcard Studio** and install it.

**Manual:**

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/korodexios/ComfyUI-KDX-Wildcard-Studio.git
# restart ComfyUI
```

Update: `git pull` in that folder, restart ComfyUI, reload the browser tab (Ctrl+F5).

No extra Python packages and no other custom nodes. Needs ComfyUI with the new frontend (sidebar tabs; tested on
ComfyUI 0.45.0, frontend 1.59.1). Optional: [KDX LLM](https://github.com/korodexios/ComfyUI-KDX-LLM) 0.9.0 or newer. The first
start installs an example library of 16 safe-for-work templates, so it works right away.

## First use

<img src="docs/images/panel-overview.webp" width="330" align="right" alt="The KDX Wildcard Studio panel">

1. Add **🎛️ KDX • Wildcard Studio** (menu **KDX/Wildcard Studio**) and connect `prompt` to a CLIP Text Encode.
2. Open the **KDX Wildcard Studio** tab in the left sidebar. If it is empty, click **Import templates**.
3. Click pills to switch categories and templates on or off. The number next to a template is how many images it makes.
4. Press **Run**. Every image moves to the next one in the plan; the node shows what comes next.
5. Open **🖼️ Gallery** to see the images sorted by template.

Step by step: [Quick start](docs/01-quick-start.md). Words used here:
[Glossary](docs/08-glossary.md).

<br clear="right">

![Wildcard Studio in a normal text-to-image workflow](docs/images/workflow.webp)

### A template in ten seconds

A **pool** is a `.txt` file with one value per line; a **template** is a sentence that uses pools:

```
The image is {__core/medium__}. It shows a woman in her __person/age__ ...
```

| You write | You get |
|---|---|
| `__person/age__` | one random line of `person/age.txt` |
| `{soft\|hard} light` | one of the options |
| `{3::often\|rare}` | weighted options |
| `{1-3$$, $$__core/flaw__}` | 1–3 different lines, joined with `, ` |

Files live in `ComfyUI/user/kdx_wildcard_studio/wildcards/` ([all the syntax](docs/07-wildcards.md)). You do not have
to write any of it by hand: that is what the builder is for.

## Features

### 🧱 Template builder: no syntax needed

Drag pools, text and groups as bubbles. Rule checks and three sample prompts are next to it while you work.
[Guide](docs/11-template-builder.md)

![Template builder](docs/images/builder.webp)

### 🔒 Keep parts: more like this one

You like the pose and the light of an image but want another face? *Keep parts* takes its prompt apart into the
wildcard picks that made it. Click what stays; the rest keeps varying. [Guide](docs/16-keep-parts.md)

### 🖼️ Gallery: which template made what

Filter by time, category, template or prompt text. The viewer shows the template, seed and full prompt of each image,
and **Pin in Studio** repeats it exactly. [Guide](docs/10-gallery.md)

![Gallery viewer](docs/images/gallery-viewer.webp)

### ✎ Pool editor: nothing is lost

Edit values and weights in the panel. Every save keeps a `.bak`, and retired values go to an archive.
[Guide](docs/12-pool-editor.md)

![Pool editor](docs/images/pool-edit.webp)

### 📦 Packs: share templates as one .zip

Export templates with every pool they use; import packs from others after checks and a preview. Your own files are
never overwritten. [Guide](docs/14-packs-guide.md)

![Importing a pack](docs/images/packs-import.webp)

### And also

- **A plan you can trust:** the counter lives on the server, survives a restart and works with every Run mode.
- **Three modes:** *sequential*, *manual* (one template, new seed each run), *pin* (exact repeat).
- **Reproducible:** drag an image back into ComfyUI and you get [the same prompt](docs/04-reproducible-images.md).
- **[Your own prompt](docs/13-your-own-prompt.md):** type it into the node or connect a text node; wildcards work there too.
- **[LLM switch](docs/17-node.md):** one pill turns KDX LLM rewriting on or off.
- **[File names](docs/17-node.md)** from the template, category, seed and date with 🏷️ KDX • Filename.
- **Remote control:** [overrides](docs/03-overrides.md) as text (`art=off, portrait.selfie=on`) and a
  [REST API](docs/05-rest-api.md).

## Example workflows

In ComfyUI: **Templates → Custom nodes → ComfyUI-KDX-Wildcard-Studio**, or the files in
[`example_workflows/`](example_workflows).

| Workflow | Shows |
|---|---|
| **1 preview the plan (no model)** | the plan moving, run after run, without loading a model: start here |
| **2 text to image** | the prompt driving a normal checkpoint workflow |
| **3 overrides and LLM switch** | per-run overrides, switching KDX LLM on and off |
| **4 all KDX nodes** | Studio → LLM → resolution → image |
| **5 Z-Image Turbo with LLM and Resolution** | the full graph below, only built-in nodes besides KDX |

![Example 5: Wildcard Studio, LLM and Resolution in one graph](docs/images/all-kdx-nodes.webp)

## Works with the other KDX packs

```mermaid
flowchart LR
  A["🎛️ Wildcard Studio<br>writes the prompt"] --> B["💬 KDX LLM<br>improves it (optional)"]
  B --> C["🎯 KDX Resolution<br>picks the size"]
  C --> D["Your sampler"]
```

Each pack works alone: [KDX LLM](https://github.com/korodexios/ComfyUI-KDX-LLM) ·
[KDX Resolution](https://github.com/korodexios/ComfyUI-KDX-Resolution).

## Documentation

| Start | Use | Reference |
|---|---|---|
| [Quick start](docs/01-quick-start.md) | [The panel](docs/09-panel.md) | [How it works](docs/02-how-it-works.md) |
| [Glossary](docs/08-glossary.md) | [Gallery and viewer](docs/10-gallery.md) | [The node: outputs, LLM, file names](docs/17-node.md) |
| [Your own theme, step by step](docs/15-tutorial-own-theme.md) | [Template builder](docs/11-template-builder.md) | [Wildcard syntax and folders](docs/07-wildcards.md) |
| [Tools in short](docs/18-tools-in-short.md) | [Keep parts](docs/16-keep-parts.md) | [Overrides](docs/03-overrides.md) |
| | [Pool editor](docs/12-pool-editor.md) | [Reproducible images](docs/04-reproducible-images.md) |
| | [Your own prompt](docs/13-your-own-prompt.md) | [REST API](docs/05-rest-api.md) |
| | [Share and install packs](docs/14-packs-guide.md) | [Pack format](docs/packs.md) |
| | [Your data and backups](docs/19-data-and-backups.md) | [Development](docs/06-development.md) |

## License

MIT — see [LICENSE](LICENSE).
