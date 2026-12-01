# The node: outputs, LLM switch, file names

## Outputs

| Output | Type | Meaning |
|---|---|---|
| `prompt` | STRING | the expanded template |
| `system_prompt` | STRING | KDX-LLM profile text of the category, or of `user_system_prompt` for your own text (empty while LLM is off) |
| `category` | STRING | category key |
| `template` | STRING | template name |
| `index` | INT | image number within the template's `repeat` (from 1) |
| `repeat_left` | INT | images left for this template |
| `llm_enabled` | BOOLEAN | LLM switch from the node, panel or `overrides` — connect to KDX-LLM Chat's `llm_enabled` |
| `state_json` | STRING | the state used for this run, as JSON |

### Your own prompt instead of a template

- Connect a text node (a String / Text node) to the `user_prompt` input. While it sends text, that text is the
  `prompt`; **mute or bypass** the text node, or leave it empty, and the template prompt comes back. No switch needed.
- Or type into the node's `user_text` box and turn `use_user_text` on ("user text"); off = templates again.
  The newer frontend also shows a socket on the box: a text node wired there replaces what is typed, and the
  switch still has to be on.
- Which text wins: **1.** a text on `user_prompt`; **2.** `user_text` (typed or wired) while `use_user_text` is on;
  **3.** the template. Details: [Your own prompt on the node](13-your-own-prompt.md).
- Wildcards work in your text: `a portrait, __core/light_sky__, {red|blue} dress`.
- The template counter waits meanwhile. Outputs: `category` = `user`, `template` = `user_prompt` (handy in
  KDX Filename and the Gallery). Dragging such an image back repeats its prompt.
- The **LLM** button on the node (the same switch as in the panel) sends your text through KDX-LLM Chat too: pick
  its instructions in `user_system_prompt`. Off = your text is the final prompt.

### Switching the LLM on and off

Connect `prompt` → Chat `prompt`, `system_prompt` → Chat `system_prompt` and `llm_enabled` → Chat `llm_enabled`,
then use the Chat's `response` as the final prompt. With the LLM pill off (or `llm=off` in `overrides`) Chat makes
no LLM call and `response` is the console prompt unchanged; with it on, Chat rewrites the prompt. No Switch node
needed. The same `llm_enabled` wire can drive other switches too.

### Naming the image files: KDX Filename

To see which template made which image, and when, add **🏷️ KDX • Filename**: connect `state_json` of the Studio
to it and its `filename_prefix` output to the Save Image node's `filename_prefix` (right-click the widget →
convert to input, or drag the wire onto it).

| Pattern | Result |
|---|---|
| `%template%_%date:yyyyMMdd_hhmmss%` (default) | `outdoor_20261119_143005` |
| `%template%_ZIT_%date:yyyyMMdd_hhmmss%` | `outdoor_ZIT_20261119_143005` |
| `%category%/%template%_%seed%` | `fashion/outdoor_901421304` (sub-folder `fashion`) |

Tokens: any key of the JSON (`%template%`, `%category%`, `%seed%`, `%index%`, `%repeat%`, `%mode%`, …),
`%a.b%` for nested values and `%date:format%` with ComfyUI's letters (`yyyy yy MM dd hh mm ss`).
Why a node: ComfyUI fills `%date%` only when it is typed straight into the Save node, and it cannot know the
template that is running; a prefix coming over a wire is never touched. ComfyUI still adds its own counter
(`_00001_`) after the prefix.
