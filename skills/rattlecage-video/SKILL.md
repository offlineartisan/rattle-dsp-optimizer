---
name: rattlecage-video
description: Make a narrated film about rattlecage work, such as a PR explainer, a how-it-works short or a progress update.
disable-model-invocation: true
---

# rattlecage-video

Make a narrated film in the style of the [demo film](../../demo/README.md). The **words come first**: every picture, music change and subtitle takes its timing from a spoken word, so a new script moves everything with it.

The film stays on this machine. Posting it, and committing any part of it, are the user's calls.

## 1. Set up

Copy [`kit/`](kit) to `~/Videos/rattlecage/<slug>/source/`. The folder name becomes the film's name. The kit is a working three-scene film, and its `README.md` holds the commands for every step below.

For a change to an existing film, edit its own `source/` and start at the step the change touches. If its README says the final audio was mixed elsewhere, that mix has to go back in after the render.

## 2. Gather the evidence

Write down what the viewer should understand at the end, in one sentence. Then collect what the film will show from the source: the diff, the benchmark output, the proof log, the PR thread. Save the data files in `source/`.

For anything that counts PRs or issues, run `fetch.py`. READMEs and earlier films lag behind GitHub.

- **Scope travels with the claim.** Speedups name the build or data they apply to and who measured them. A proof covers the Rattle kernel, and the backport relies on tests.
- **People are quoted exactly.** Attribute to the project, and keep one maintainer's opinion as one maintainer's. Turned-down work is part of the story.
- **Embargoed work stays out:** private repos, and anything that began in [rattlecage-bounties](../rattlecage-bounties/SKILL.md).

**Done when** every claim you plan to make has a source you opened, and `source/README.md` lists each one with what it does not cover.

## 3. Write the words

Fill in `LINES` in `narration.py`. Write for someone who has never seen the code: short spoken sentences, one idea each, and a slow pace with room to look. A short explainer runs 1.5 to 2.5 minutes, at about 150 words a minute.

- **Numbers are spelled out** in the script. `SCREEN` turns them back into digits for the subtitles.
- **Hard names get a pronunciation:** `[Kokkos](/kˈOkOs/)`, or a respelling such as "Tomo Pie" with an entry in `SCREEN`.

Run `voice.py`. It prints the exact words that `say()` can wait for.

**Done when** the script reads clearly with no picture, and its length fits.

## 4. Draw it

**Show, don't tell.** Each scene makes the thing itself move: numbers travelling through lanes, a read falling off the end of an array, one square per pull request. A chart earns a scene only when the comparison is the point.

Write one function per scene in `render.py`, with cues from `say()`. Use the primitives in `demo/film/paint.py`, and `fit()` for text in a card. Captions are one short sentence that says what the picture means. For worked examples, read `render.py` in an earlier film under `~/Videos/rattlecage/`.

Compute what you draw from the saved data, and `assert` each number the narrator says beside it. A stale script then stops the render.

## 5. Check the stills

Run `cues.py`, then `render.py`, and open `stills/sheet.png`. Open full size any frame with dense text.

**Done when** in every scene the text sits inside its card, nothing overlaps, each picture matches the words spoken over it, and the scene stays up long enough to read.

## 6. Render and hand over

Run `render.py film`. If the film reports live state, run `fetch.py` again afterwards: a merge can land during a render, and the asserts will say so. Fix the words and render again.

Then check the file: its length matches `cues.py`, and sampled frames from the video look right. Save the strongest still as `<slug>-poster.png`, and fill in `COMMIT` in `source/README.md`.

Reply with the video embedded by absolute path, then:

- what it covers, in a few bullets
- what you could not check. You can't hear the voice, so name the words most likely to sound wrong.
- anything that will date it, and the paths to the subtitles and sources
