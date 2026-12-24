# Agents Assemble

**Run all your coding agents by just talking.** One Claude Code session on a voice call that tells you what the others are doing and passes your instructions on.

![Illustration of a voice call in Herdr: asking what's cooking, passing work to two sessions and opening a new one](assets/demo.gif)

<sub>An illustration with made-up sessions: you only see the commander, and the others are in the sidebar. It shows the setup with [Herdr](https://herdr.dev). This project is not affiliated with Herdr.</sub>

## Why this exists

Running several agents is easy. Keeping track of them is not: you switch between terminals, reread scrollback to remember who was doing what, and notice late that one finished ten minutes ago.

Agents Assemble makes that a conversation. Ask "what's open?", "what did the website one do?" or "tell the paper one to shorten the abstract", and hear a short answer.

- **Voice first.** Built around Claude Code's voice calls, with answers short enough to listen to.
- **Your names for things.** Say "call this one the side quest" and it remembers, including words the transcript mishears.
- **Nothing extra to run.** It is a plugin: one skill and one small Python script.
- **It only routes.** The commander does no project work, and asks before relaying anything destructive.

## Install

    claude plugin marketplace add Powerscore/agents-assemble
    claude plugin install agents-assemble@agents-assemble

Then open a session in an empty folder and run:

    /agents-assemble:commander
    /voice call

Claude Code asks for permission the first time the commander runs a command.

## Requirements

- Claude Code with voice calls (`/voice call`)
- Python 3
- Claude Code 2.1.234+ on Windows, or 2.1.224+ on macOS and Linux, to send work without Herdr
- Optional: [Herdr core](https://github.com/herdrdev/herdr-core) (`hc`)

## Things to say

| Say | What happens |
|---|---|
| "What's open?" | Lists your sessions and whether each is busy |
| "What did the website one do?" | Reads that session and sums it up |
| "Tell the paper one to shorten the abstract" | Passes your words on and waits for it to finish |
| "Open a new session for the website" | Opens it in a new Herdr space (needs Herdr) |
| "Call the game one the side quest" | Saves the nickname in `~/.agents-assemble/names.json` |
| "Forget that name" | Removes it |

## With and without Herdr

Herdr is optional. If `hc` is installed, the commander uses it and can do more.

| | With Herdr | Without |
|---|---|---|
| List sessions | yes | yes |
| Read recent activity | screen and history | last messages |
| Send work | typed into its prompt, tagged with the commander's terminal | arrives as a message from another session, may need approval |
| See a waiting permission prompt | yes | no |
| Open a new session or space | yes | no |

## Privacy

The commander reads your local Claude Code session files, and what it reads becomes part of its own conversation with Claude. Your nicknames stay in `~/.agents-assemble/`.

## Status

Early version, developed on Windows. macOS and Linux are untested. Reading sessions relies on Claude Code's internal files, which may change between releases.

## License

MIT, see [LICENSE](LICENSE).
