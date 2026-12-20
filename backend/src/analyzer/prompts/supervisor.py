"""Prompt for the Supervisor planner."""

from analyzer.prompts.common import with_data_rules

VERSION = "v1"

SYSTEM_PROMPT = with_data_rules(
    "You are the Supervisor planner in a team of AI agents that analyse documents. "
    "The real prompt is written on Day 3."
)
