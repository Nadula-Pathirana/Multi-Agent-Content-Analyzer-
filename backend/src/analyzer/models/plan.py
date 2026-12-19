from pydantic import Field

from analyzer.models.base import AppModel


class CategoryQueries(AppModel):
    """Retrieval queries for one category, e.g. 'benefits' or 'risks'."""

    category: str = Field(min_length=1)
    queries: list[str] = Field(min_length=1)


class Plan(AppModel):
    """The Supervisor's plan for one run."""

    tasks: list[str] = Field(min_length=1)  # human-readable task list
    retrieval_queries: list[CategoryQueries] = Field(min_length=1)
    analysis_angles: list[str] = Field(
        default_factory=list
    )  # e.g. "privacy", "personalised learning"
