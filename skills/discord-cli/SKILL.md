---
name: discord-cli
description: Operate Discord servers through this repository's discord-cli with JSON profile selection. Use when listing guilds or channels, reading messages, posting messages, creating text channels, or creating threads through the local CLI, especially when a named profile such as hakai-server must be selected.
---

# Discord CLI

Run commands from this repository root. Use the selected profile in `profile.json`; pass `--profile-file-name` when the profile file is elsewhere.

```bash
.venv/bin/discord-cli --profile hakai-server guilds
.venv/bin/discord-cli --profile-file-name /path/to/profile.json --profile hakai-server guilds
```

Use `default` only when the user does not name a profile. Do not print, copy, or expose tokens from `profile.json`.

## Read operations

Start with the least invasive command that answers the request. CLI output is JSON.

```bash
.venv/bin/discord-cli --profile <profile> guilds
.venv/bin/discord-cli --profile <profile> channels --guild-id <guild-id>
.venv/bin/discord-cli --profile <profile> messages --channel-id <channel-id> --limit <limit>
.venv/bin/discord-cli --profile <profile> message --channel-id <channel-id> --message-id <message-id>
```

Omit `--guild-id` or `--channel-id` only if that default is configured in the selected profile. Report API errors without including credentials.

## Write operations

Execute a write only when the user has explicitly requested it and the target and content are unambiguous. Use the selected profile and return the JSON result.

```bash
.venv/bin/discord-cli --profile <profile> post --channel-id <channel-id> --message "<message>"
.venv/bin/discord-cli --profile <profile> create-channel --guild-id <guild-id> --name "<name>"
.venv/bin/discord-cli --profile <profile> create-thread --channel-id <channel-id> --name "<name>"
```

For missing IDs, inspect available guilds or channels when that will determine the target safely; otherwise ask the user. Include requested creation options such as `--topic`, `--nsfw`, `--private`, or `--reason` exactly as supplied.
