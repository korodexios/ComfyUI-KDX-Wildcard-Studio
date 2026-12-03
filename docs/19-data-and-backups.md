# Your data and backups

Everything KDX Wildcard Studio keeps is in one folder, `<ComfyUI>/user/kdx_wildcard_studio/` (ComfyUI's user directory,
the same on Windows, Linux and the portable build):

```
user/kdx_wildcard_studio/
  config.json     categories, templates, repeat, on_end, mode, LLM switch, wildcard folders
  state.json      the counter (where the sequence is, run count, next seed)
  wildcards/      your wildcard library: templates/*.txt and the files they use
```

Before 0.7.13 the folder was `user/kdx_wildcard_studio/`. The first start of 0.7.13 renames it (nothing is copied or
deleted); a link that pointed into the old folder, for example Impact Pack's `custom_wildcards`, has to be pointed
at the new one.

To back up or move your setup, copy this folder (it is also included when you back up ComfyUI's `user`
folder). The node pack itself holds no data, so updating or reinstalling it loses nothing.
