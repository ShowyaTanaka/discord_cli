from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


class CrudOperation(StrEnum):
    """Operations that can be permitted for a CLI profile."""

    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"


ALL_CRUD_OPERATIONS = frozenset(CrudOperation)


@dataclass(frozen=True)
class Settings:
    token: str
    default_guild_id: int | None
    default_channel_id: int | None
    message_fetch_limit: int
    allowed_operations: frozenset[CrudOperation] = field(
        default_factory=lambda: ALL_CRUD_OPERATIONS
    )


DEFAULT_CONFIG_PATH = Path("profile.json")


def load_settings(
    env_path: str | Path | None = None,
    *,
    profile_file_name: str | Path | None = None,
    profile: str | None = None,
) -> Settings:
    """Load settings from a selected JSON profile, or legacy environment variables.

    When ``profile_file_name`` is omitted, ``profile.json`` in the current directory
    is used if it exists.  This keeps existing .env-based installations working.
    """
    profile_file_path = (
        Path(profile_file_name)
        if profile_file_name is not None
        else DEFAULT_CONFIG_PATH
    )
    if profile_file_name is not None or (
        env_path is None and profile_file_path.is_file()
    ):
        return _load_json_settings(
            profile_file_path, profile or os.getenv("DISCORD_CLI_PROFILE", "default")
        )

    if env_path is not None:
        load_dotenv(env_path, override=False)
    else:
        load_dotenv(override=False)

    token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
    if not token:
        raise ValueError(
            "DISCORD_BOT_TOKEN is required. Set it in .env or environment variables."
        )

    return Settings(
        token=token,
        default_guild_id=_read_optional_int("DEFAULT_GUILD_ID"),
        default_channel_id=_read_optional_int("DEFAULT_CHANNEL_ID"),
        message_fetch_limit=_read_positive_int("MESSAGE_FETCH_LIMIT", default=20),
    )


def _load_json_settings(profile_file_path: Path, profile_name: str) -> Settings:
    try:
        raw_config = json.loads(profile_file_path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"Profile file not found: {profile_file_path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"Invalid JSON in profile file {profile_file_path}: {exc.msg}"
        ) from exc

    if not isinstance(raw_config, dict):
        raise ValueError("Profile file must contain a JSON object.")

    profiles = raw_config.get("profiles")
    if not isinstance(profiles, dict):
        raise ValueError('Profile file must contain a "profiles" object.')

    values = profiles.get(profile_name)
    if not isinstance(values, dict):
        available = ", ".join(sorted(str(name) for name in profiles)) or "(none)"
        raise ValueError(
            f'Profile "{profile_name}" was not found. Available profiles: {available}'
        )

    token = _read_profile_string(values, "DISCORD_BOT_TOKEN")
    if not token:
        raise ValueError(f'DISCORD_BOT_TOKEN is required in profile "{profile_name}".')

    return Settings(
        token=token,
        default_guild_id=_read_profile_optional_int(values, "DEFAULT_GUILD_ID"),
        default_channel_id=_read_profile_optional_int(values, "DEFAULT_CHANNEL_ID"),
        message_fetch_limit=_read_profile_positive_int(
            values, "MESSAGE_FETCH_LIMIT", default=20
        ),
        allowed_operations=_read_profile_allowed_operations(values),
    )


def _read_profile_string(values: dict[str, Any], name: str) -> str:
    value = values.get(name, "")
    if not isinstance(value, str):
        raise ValueError(f"{name} must be a string.")
    return value.strip()


def _read_profile_optional_int(values: dict[str, Any], name: str) -> int | None:
    value = values.get(name)
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        raise ValueError(f"{name} must be an integer.")
    if isinstance(value, int):
        return value
    if not isinstance(value, str):
        raise ValueError(f"{name} must be an integer.")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be an integer.") from exc


def _read_profile_positive_int(values: dict[str, Any], name: str, default: int) -> int:
    value = _read_profile_optional_int(values, name)
    if value is None:
        return default
    if value <= 0:
        raise ValueError(f"{name} must be a positive integer.")
    return value


def _read_profile_allowed_operations(
    values: dict[str, Any],
) -> frozenset[CrudOperation]:
    """Read an optional CRUD allow-list from a JSON profile.

    Profiles created before this setting existed retain their current behavior by
    allowing all operations. An explicitly empty list is valid and blocks every
    CLI command.
    """
    value = values.get("ALLOWED_OPERATIONS")
    if value is None:
        return ALL_CRUD_OPERATIONS
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError(
            "ALLOWED_OPERATIONS must be an array containing CRUD operation names."
        )

    try:
        return frozenset(CrudOperation(item.lower()) for item in value)
    except ValueError as exc:
        allowed = ", ".join(operation.value for operation in CrudOperation)
        raise ValueError(
            f"ALLOWED_OPERATIONS contains an unknown operation. Allowed values: {allowed}."
        ) from exc


def _read_optional_int(name: str) -> int | None:
    raw_value = os.getenv(name, "").strip()
    if not raw_value:
        return None
    return int(raw_value)


def _read_positive_int(name: str, default: int) -> int:
    raw_value = os.getenv(name, "").strip()
    if not raw_value:
        return default

    value = int(raw_value)
    if value <= 0:
        raise ValueError(f"{name} must be a positive integer.")
    return value
