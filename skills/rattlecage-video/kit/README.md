# Rebuild this film

The film imports its look and score from `demo/film` in [rattlecage](https://github.com/offlineartisan/rattlecage), at commit COMMIT. It needs JuliaMono, uv, ffmpeg and EGL. From this directory:

```sh
export PYTHONPATH="$HOME/rattle"                # your rattlecage checkout
uv run --no-project --python 3.12 voice.py      # only after editing narration.py
uv run --no-project --with numpy python cues.py # soundtrack and subtitles
uv run --no-project --with moderngl --with pycairo --with numpy python render.py       # stills
uv run --no-project --with moderngl --with pycairo --with numpy python render.py film  # video
```

## Where the details come from

- **Claim on screen:** source, and what it does not cover.
