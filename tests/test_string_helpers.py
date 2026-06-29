"""Tests for string helper utilities."""

from src.utils.string_helpers import (
    camel_to_snake,
    capitalize_words,
    slugify,
    snake_to_camel,
    truncate,
)


class TestSlugify:
    def test_basic_text(self):
        assert slugify("Hello World") == "hello-world"

    def test_special_characters(self):
        assert slugify("Hello, World!") == "hello-world"

    def test_custom_separator(self):
        assert slugify("Hello World", separator="_") == "hello_world"

    def test_unicode(self):
        assert slugify("Héllo Wörld") == "hello-world"

    def test_multiple_spaces(self):
        assert slugify("Hello   World") == "hello-world"

    def test_empty_string(self):
        assert slugify("") == ""


class TestTruncate:
    def test_short_text(self):
        assert truncate("Hi", 10) == "Hi"

    def test_exact_length(self):
        assert truncate("Hello", 5) == "Hello"

    def test_truncates_at_word_boundary(self):
        result = truncate("Hello beautiful world", 15)
        assert result == "Hello..."

    def test_custom_suffix(self):
        result = truncate("Hello beautiful world", 18, suffix="…")
        assert result == "Hello beautiful…"


class TestCapitalizeWords:
    def test_basic(self):
        assert capitalize_words("hello world") == "Hello World"

    def test_with_exceptions(self):
        result = capitalize_words("the lord of the rings")
        assert result == "The Lord of the Rings"

    def test_custom_exceptions(self):
        result = capitalize_words("hello and world", exceptions=["and"])
        assert result == "Hello and World"


class TestCamelToSnake:
    def test_camel_case(self):
        assert camel_to_snake("camelCase") == "camel_case"

    def test_pascal_case(self):
        assert camel_to_snake("PascalCase") == "pascal_case"

    def test_already_snake(self):
        assert camel_to_snake("already_snake") == "already_snake"


class TestSnakeToCamel:
    def test_to_camel(self):
        assert snake_to_camel("hello_world") == "helloWorld"

    def test_to_pascal(self):
        assert snake_to_camel("hello_world", pascal=True) == "HelloWorld"

    def test_single_word(self):
        assert snake_to_camel("hello") == "hello"
