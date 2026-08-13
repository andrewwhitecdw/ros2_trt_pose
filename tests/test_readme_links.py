import re
from pathlib import Path


def test_readme_links_no_space_between_bracket_and_paren():
    """Ensure README links use valid Markdown syntax: [text](url)."""
    readme = Path(__file__).resolve().parents[1] / "README.md"
    assert readme.exists(), "README.md not found"
    content = readme.read_text(encoding="utf-8")

    # A space between ] and ( breaks Markdown link rendering.
    broken_links = re.findall(r"\[([^\]]+)\]\s+\(", content)
    assert not broken_links, (
        f"Found broken Markdown links in README.md: {broken_links}"
    )
