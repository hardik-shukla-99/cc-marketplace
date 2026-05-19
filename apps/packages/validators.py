from typing import Annotated, Literal

from pydantic import BaseModel, field_validator


class SkillManifest(BaseModel):
    kind: Literal["skill"] = "skill"
    skill_file: str
    trigger_phrase: str
    description: str = ""


class AgentManifest(BaseModel):
    kind: Literal["agent"] = "agent"
    agent_file: str
    system_prompt: str = ""
    tools: list[str] = []


class McpExtensionManifest(BaseModel):
    kind: Literal["mcp_extension"] = "mcp_extension"
    server_command: str
    args: list[str] = []
    env: dict[str, str] = {}


_MANIFEST_BY_KIND = {
    "skill": SkillManifest,
    "agent": AgentManifest,
    "mcp_extension": McpExtensionManifest,
}


def validate_manifest(kind: str, manifest: dict) -> dict:
    """Validate and return the manifest dict. Raises ValueError if invalid."""
    cls = _MANIFEST_BY_KIND.get(kind)
    if cls is None:
        raise ValueError(f"Unknown package kind: {kind!r}")
    validated = cls(**manifest)
    return validated.model_dump()
