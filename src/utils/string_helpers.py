"""String manipulation utility functions."""

import re
import unicodedata


def slugify(text: str, separator: str = "-") -> str:
    """Convert text to a URL-friendly slug.

    Normalizes unicode, removes non-alphanumeric characters,
    and replaces whitespace with the separator.
    """
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\w\s-]", "", text).strip().lower()
    text = re.sub(r"[-\s]+", separator, text)
    return text


def truncate(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate text to max_length, adding suffix if truncated.

    If the text is shorter than or equal to max_length, returns it unchanged.
    Otherwise truncates at the last word boundary before max_length.
    """
    if len(text) <= max_length:
        return text

    truncated = text[: max_length - len(suffix)]
    last_space = truncated.rfind(" ")
    if last_space > 0:
        truncated = truncated[:last_space]
    return truncated + suffix


def capitalize_words(text: str, exceptions: list[str] | None = None) -> str:
    """Capitalize each word in text, except for specified exceptions.

    Common articles/prepositions can be excluded from capitalization
    unless they appear at the start of the string.
    """
    if exceptions is None:
        exceptions = ["a", "an", "the", "in", "on", "at", "to", "for", "of", "with"]

    words = text.split()
    result = []
    for i, word in enumerate(words):
        if i == 0 or word.lower() not in exceptions:
            result.append(word.capitalize())
        else:
            result.append(word.lower())
    return " ".join(result)


def camel_to_snake(name: str) -> str:
    """Convert camelCase or PascalCase to snake_case."""
    s1 = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


def snake_to_camel(name: str, pascal: bool = False) -> str:
    """Convert snake_case to camelCase or PascalCase."""
    components = name.split("_")
    if pascal:
        return "".join(x.capitalize() for x in components)
    return components[0] + "".join(x.capitalize() for x in components[1:])
