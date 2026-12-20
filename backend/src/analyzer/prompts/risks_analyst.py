"""Prompt for the Risks Analyst."""

from analyzer.prompts.common import with_data_rules

VERSION = "v1"

SYSTEM_PROMPT = with_data_rules(
    "You are the Risks Analyst in a team of AI agents that analyse documents. "
    "The real prompt is written on Day 4."
)
