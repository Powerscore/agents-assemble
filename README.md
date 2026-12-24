# Agent Commander

One Claude Code session that runs your others, by voice. Ask what is open, what a session has been doing, or give it work.

## Requirements

- Claude Code with voice calls (`/voice call`)
- Python 3
- Without Herdr: Claude Code 2.1.234+ on Windows, 2.1.224+ on macOS and Linux
- Optional: [Herdr core](https://github.com/herdrdev/herdr-core) (`hc`)

## Install

    claude plugin marketplace add Powerscore/agent-commander
    claude plugin install agent-commander@agent-commander

## Use

Open a session in an empty folder, then:

    /agent-commander:commander
    /voice call

## Nicknames

Call your sessions what you like. Say "call the one in my thesis folder *the paper*", then "what is the paper doing?". The commander offers to set names up the first time, learns from your corrections (including words the voice transcript mishears), and keeps them in `~/.agent-commander/names.json`.

## With and without Herdr

| | With Herdr | Without |
|---|---|---|
| List sessions | yes | yes |
| Read recent activity | screen and history | last messages |
| Send work | typed into its prompt, tagged with the commander's terminal | arrives as a message from another session, may need approval |
| See a waiting permission prompt | yes | no |

## Privacy

The commander reads your local Claude Code session files. Your nicknames are kept in `~/.agent-commander/`, outside this repository.

## Status

First version. Reading relies on Claude Code's internal session files, which may change between releases.

## License

MIT, see [LICENSE](LICENSE).
