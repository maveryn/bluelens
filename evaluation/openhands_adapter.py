"""Optional public practice adapter for OpenHands SDK 1.73.1. One case per process."""

import json
from typing import Literal


def make_agent(llm, desk, description):
    """Register only the benchmark tool. No provider calls or storage are configured here."""
    from openhands.sdk import Agent
    from openhands.sdk.tool import (
        Action,
        Observation,
        Tool,
        ToolDefinition,
        ToolExecutor,
        register_tool,
    )
    from pydantic import Field, create_model

    class DeskObservation(Observation):
        pass

    class Execute(ToolExecutor):
        def __call__(self, action, conversation=None):
            args = action.args_json
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except ValueError as exc:
                    raise ValueError("Invalid tool JSON") from exc
            return DeskObservation.from_text(
                text=json.dumps(desk.call(action.method, args), ensure_ascii=False)
            )

    Args = create_model(
        "DeskAction",
        __base__=Action,
        method=(Literal[tuple(desk.methods)], ...),
        args_json=(
            str | dict,
            Field(
                description="JSON string encoding only the fields for this method. For no fields pass {}."
            ),
        ),
    )

    class BenchmarkCallTool(ToolDefinition):
        @classmethod
        def create(cls, conv_state=None, **params):
            return [
                cls(
                    action_type=Args,
                    observation_type=DeskObservation,
                    description=description,
                    executor=Execute(),
                )
            ]

    register_tool("BenchmarkCallTool", BenchmarkCallTool)
    return Agent(
        llm=llm, tools=[Tool(name="BenchmarkCallTool")], include_default_tools=[]
    )
