"""Default and custom exclusion rule sets for archiving."""

from dataclasses import dataclass, field
from typing import List


@dataclass
class ExclusionProfile:
    """A set of exclusion patterns for archiving."""
    name: str
    patterns: List[str] = field(default_factory=list)


# NextJS default exclusions
NEXTJS_DEFAULT = ExclusionProfile(
    name="NextJS Default",
    patterns=[
        "node_modules/",
        ".git/",
        ".next/",
        ".env.local",
        "eslint.config.mjs",
        "postcss.config.mjs",
        "dev_docs/",
        "README.md",
        "*.tar.gz",
    ],
)

# Django default exclusions
DJANGO_DEFAULT = ExclusionProfile(
    name="Django Default",
    patterns=[
        ".git/",
        "__pycache__/",
        "*.pyc",
        "venv/",
        ".env",
        "db.sqlite3",
        "staticfiles/",
        "README.md",
        "*.tar.gz",
    ],
)

# Available profiles
PROFILES = {
    "nextjs": NEXTJS_DEFAULT,
    "django": DJANGO_DEFAULT,
}


def get_profile(name: str) -> ExclusionProfile:
    """Get a predefined exclusion profile by name."""
    return PROFILES.get(name, ExclusionProfile(name="Custom", patterns=[]))


def get_profile_names() -> List[str]:
    """Get list of available profile names."""
    return list(PROFILES.keys())