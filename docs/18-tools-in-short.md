# Gallery, builder, pools and packs in short

One page with everything the tools do. The guides with screenshots are linked from the [README](../README.md#documentation).

## Gallery

**🖼️ Gallery** in the panel opens every image KDX Wildcard Studio made, grouped by category and template, any number of
images per template (newest first). Filter by time (last hour … everything, or "since" a date and time), category,
template or prompt text, and keep only the newest N per template. A click on an image opens the viewer: large image
with what made it next to it (template, category, seed, image number, size, file, the full prompt with a copy button),
← → to move, a click on the image for 1:1 zoom, I to hide the details, Esc or a click beside the image to close.
"Pin in Studio" switches the panel to pin mode with that template and seed to repeat the image exactly.
"🔒 Keep parts" takes the prompt apart into its wildcard picks: keep the pose, the clothes, the place or the light, and
the rest (face, hair, expression …) keeps varying; any part can also be replaced by other pools or words. The result goes onto the node, into a new template or into the
builder; see [Keep parts](16-keep-parts.md).
Images of NSFW templates (a word of the name starts with `nsfw`, `akt` or `sheer`: `nsfw_detail`, `outdoor_nsfw`) appear only while the panel's **NSFW** switch
is on; the same switch lets you add and import those templates.

The gallery reads only the text chunks of the PNG files in the ComfyUI output folder (never the pixels) and needs no
extra file: images saved after a KDX Wildcard Studio run carry their template and seed, and since 0.6.9 the expanded prompt.

## Template builder

**🧱 Builder** in the panel opens a canvas where you put a template together from bubbles, without writing wildcard
syntax. The template reads left to right like the sentence it makes:

- **Text bubbles**: click and type any words; they go into the template as they are (no pool needed). Spaces at the ends
  count. Drag a text bubble by its ⠿ grip.
- **Pool bubbles** (`folder/file`): one random value of that pool per image. Click one to see its values and which
  templates use it.
- **Group boxes**: ⑂ *one of* picks one option per image (`{a|b}`), the number in front of an option is its weight;
  ◐ *sometimes* has an empty option, so the content shows in about half the images (`{a|}`); ⁂ *pick several* picks
  a number of different options and joins them (`{1-2$$ $$a|b|c}`). Every option is a lane that takes bubbles,
  groups included. ▾ folds a group.

The **palette** on the left has three tabs: **Pools** (the folders of your library, with search), **Sentences** (ready
sentences for a woman, a man or no person with the library's default pools: medium, person, expression + mood picked
together, hair and face, clothing, pose or scene bundle, place, light, shot, realism, palette) and **Text & groups**.
Drag anything into the template or into a group's option, or press ＋ to add it after the selected bubble. Drag bubbles
to reorder them. With a bubble selected: ← → move it, ◐ / ⑂ wrap it in a group, ⧉ duplicates, Del removes.
Ctrl+Z / Ctrl+Y undo and redo. **Text** shows the line as text to edit or paste; **Apply** turns it back into bubbles.

On the right: the rule checks and three random images (**⟳ Again** for new seeds). The checks warn before saving:
exactly one shot with an aspect ratio `N:N`, no clothing in NSFW templates, sky light only with outdoor places,
expressions always with a mood, full `__folder/file__` tokens that exist, one line, and a name (`_woman` / `_man`)
that matches the pronouns. **Save** writes `templates/<name>.txt` in the wildcard folder and can add it to a category.
**Save as…** saves a copy under a new name (suggested: `<name>_copy_woman` …) in the same category and leaves the
open template as it is; after opening a template, Save reads **Save (replace)**.
An existing file is replaced only after you confirm, and the old one is kept as `<name>.txt.bak`. **Open…** loads any
existing template as bubbles; a file with several lines (random alternatives) opens as one group of them.

### Editing pools

**✎** next to a pool in the palette opens the pool editor: the description at the top of the file and every value with
its weight. Type to change a value, set its weight, drag ⠿ to reorder, ＋ value (or Enter) to add one and ✕ to retire
one. **＋ New pool** above the pool list (or the ＋ next to a folder) creates a pool in a folder you pick from the list, or
in a new one (＋ New folder…; names: `a-z`, `0-9`, `_`, folders also `-` and `/` for a subfolder; an existing
pool is never overwritten). Beside the list you see which templates and pools use it, the checks and three prompts made
with your edit. Words or ages that describe a minor, broken weights, unbalanced braces and unknown tokens block the
save; a full stop at the end, double spaces, duplicates and clothing in a pool an NSFW template uses are warnings.

Nothing is ever deleted: each save keeps the old file as `<pool>.txt.bak`, and a value you retire or rewrite is
appended, with the date, to `wildcards_archive/<folder>/<pool>_archive.txt` next to your wildcard folder (outside the
library, so it is never picked). **Retire pool** moves a whole pool there, and only when nothing uses it. Templates
(`templates/`) and installed packs (`packs/`) are not edited here.

## Packs: share templates

**📦 Packs** in the panel shares templates with other people as one `.zip` and installs packs you get from them.

- **Export**: tick templates, give the pack a name, your nickname and a license (default CC0-1.0, or CC-BY-4.0 for credit),
  **Check**, then **⇩ Download .zip**. The pack carries every pool the templates use, followed through the values
  (a pool whose values use other pools brings those too), plus a `pack.json` with the file list and md5 sums.
- **Import**: drop a pack `.zip`. Before anything is written you see the checks, what it adds, which of its pools
  you already have (same or different values) and three example prompts. **Install** puts it into its own folder
  `packs/<pack>/` of your wildcard library and its templates as `templates/<pack>_<name>.txt`, and can add them to a
  category (an existing one or a new one). Your own pools and templates are never overwritten: the pack's tokens
  point at its own copies.
- **Installed**: every pack with its version, author and license; **Uninstall…** removes its folder and its
  templates after you confirm (a template you edited after installing is kept).

A pack is text only. Import accepts only `.txt` files and `pack.json`, no paths outside the zip, no links, at most
8 MB (1 MB per file), UTF-8. Then the library rules are checked: one weight per line, balanced `{ }`, every token
found in the pack, adults only (words that put a minor in the picture and ages under 18 are refused), no NSFW
template in a pack that says `nsfw: false`. NSFW packs follow the NSFW switch. Details: [Packs](packs.md).
