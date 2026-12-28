<p align="center"><img src="docs/images/banner.png" alt="Type It Messy: a free MCP server and prompt improver that turns rough words into a clear AI prompt" width="900"></p>

<h1 align="center">Type It Messy</h1>

<p align="center"><b>A free, local prompt improver and MCP server.</b><br>
Write the way you talk. Get a clear prompt with the right professional keywords for Claude, ChatGPT, Cursor, Gemini and other AI tools.</p>

<p align="center">
<img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-7b5311">
<img alt="Node 18+" src="https://img.shields.io/badge/node-%E2%89%A518-17102e">
<img alt="Zero dependencies" src="https://img.shields.io/badge/dependencies-0-177a46">
<img alt="MCP server" src="https://img.shields.io/badge/MCP-server-a1721e">
</p>

<p align="center"><img src="docs/demos/01-send-straight-back.gif" width="760" alt="Type @messy in your AI chat, review the improved prompt, and send it straight back"></p>

## What it does

You don't need to learn prompt engineering or the right keywords. Type `@messy` and your rough message. Type It Messy:

- **structures your prompt** (goal, constraints, steps),
- **adds the professional terms** for what you described in everyday words ("the button should bounce" becomes *spring animation*),
- **sends along how your AI understood you**, so you can check it,
- and hands it back to your AI, which starts working.

It runs on your computer. No account, no API key, no dependencies. English and Swedish.

## Install

1. Install [Node.js](https://nodejs.org) 18 or newer.
2. Download this repository (**Code → Download ZIP**) or `git clone https://github.com/hugowallsten/typeitmessy.git`.
3. Windows: double-click **`TypeItMessy.bat`**. Mac/Linux: run `node setup.js`.
4. Restart your AI app and write `@messy lista`.

Claude Code in one line:

```sh
claude mcp add --scope user at -- node /full/path/to/typeitmessy/server.js --mcp
```

Other apps (Claude Desktop, Cursor, VS Code, Windsurf, Gemini CLI, LM Studio, Codex CLI): see [docs/CONNECT.md](docs/CONNECT.md). Support depends on the app's MCP support; it has not been tested in all of them.

## The @messy functions

`@messy` alone, or `@messy lista`, shows this list in your chat.

| Write | Use it |
|---|---|
| `@messy auto` | when you are not sure |
| `@messy build` | to build something new: app, page, feature |
| `@messy bug` | when something is broken |
| `@messy research` | when you need facts with sources |
| `@messy write` | for emails, posts and other text |
| `@messy expert` | for professional work, e.g. `@messy expert design a logo` |
| `@messy roleplay` | to practise a conversation or play a scene |
| `@messy teacher` | when it must be good: a separate agent tests and grades the work in rounds (Swedish: `@messy lärare`) |
| `@messy think` | for tricky decisions |
| `@messy risen` | for analysis and plans in several steps |
| `@messy claude` | for a structured XML prompt |
| `@messy quick` | for small things |
| `@messy clean` | to only fix the language |
| `@messy direct` | to skip the window |
| `@messy keyword` | to see or change your industry |

<p align="center"><img src="docs/demos/02-functions.gif" width="760" alt="Autocomplete list of all @messy functions"></p>

## Keyword: industry words

Pick your line of work. Everyday wording is matched to professional terms, and a short checklist reminds the AI what to keep an eye on. **Web and app design** is built in.

<p align="center"><img src="docs/demos/03-industry-words.gif" width="760" alt="Everyday words become professional industry keywords"></p>

Add your own words by typing them or loading a `.txt` / `.json` file:

```
mise en place = prep everything, get ready before | all ready before service
! Allergens are labelled
```

Or ask your AI: *"make Type It Messy words for restaurants and activate them"*.

## Roleplay and expert prompts

`@messy roleplay` builds roleplay instructions from your idea. `@messy expert` gives the AI a role in your field. Research suggests expert personas help with writing and similar tasks but can lower factual accuracy ([Hu et al.](https://arxiv.org/abs/2603.18507)), so use `research` for plain facts.

<p align="center"><img src="docs/demos/04-roleplay.gif" width="760" alt="Roleplay prompt generator"></p>
<p align="center"><img src="docs/demos/05-expert.gif" width="760" alt="Expert role prompt"></p>

## Also included

- Follow-up memory per project
- Token calculator and monthly budget planner
- Your own prompt styles (templates)
- Built-in help chat

## Privacy

Everything listens on `127.0.0.1` and stays on your computer. The optional AI rewrite with a cloud provider is off by default. The connected AI receives the finished prompt, as with anything you send it.

## FAQ

**Is it free?** Yes, MIT license.

**Which AI does it work with?** Any app that supports MCP. Without MCP, open the window (`npm run app`), copy the result and paste it into any chatbot.

**Nothing happens when I type `@messy`.** Restart your AI app, check that the `at` tool is enabled, or write `messy: your text`.

## På svenska

**Type It Messy** är en gratis promptförbättrare och MCP-server. Skriv slarvigt, så får din AI en tydlig prompt med rätt facktermer och nyckelord för din bransch. Skriv `@messy lista` för att se allt. Språket byter du uppe till höger i appen.

## Development

```sh
npm test
python3 scripts/make-images.py     # logo, banner, social preview
python3 scripts/record-demos.py    # demo GIFs (needs playwright and ffmpeg)
```

[How to](docs/HOW_TO.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## License

A **JARVD** product, owned by Ivrell Wallsten AB and Ravalation AB. MIT, see [LICENSE](LICENSE).
