from pydantic import Field

from analyzer.models.base import AppModel
from analyzer.models.citations import Citation


class FinalReport(AppModel):
    """The final report. Eight sections, in this order."""

    executive_summary: str = Field(min_length=1)
    introduction: str = Field(min_length=1)
    key_findings: str = Field(min_length=1)
    benefits_and_opportunities: str = Field(min_length=1)
    risks_and_challenges: str = Field(min_length=1)
    balanced_discussion: str = Field(min_length=1)
    conclusion: str = Field(min_length=1)
    limitations: list[str] = Field(
        default_factory=list
    )  # the 8th section: specific issues and gaps

    citations: list[Citation] = Field(default_factory=list)  # every citation used in the sections


# The order of the sections as headings, for the Markdown output in task 1.7.8.
REPORT_SECTION_TITLES: list[tuple[str, str]] = [
    ("executive_summary", "Executive Summary"),
    ("introduction", "Introduction"),
    ("key_findings", "Key Findings"),
    ("benefits_and_opportunities", "Benefits and Opportunities"),
    ("risks_and_challenges", "Risks and Challenges"),
    ("balanced_discussion", "Balanced Discussion"),
    ("conclusion", "Conclusion"),
    ("limitations", "Limitations"),
]
