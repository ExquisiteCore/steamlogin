from __future__ import annotations

from collections.abc import Iterator, Mapping
from typing import Any


class VdfParseError(ValueError):
    pass


def parse_vdf(text: str) -> dict[str, Any]:
    tokens = list(_tokenize(text))
    parser = _Parser(tokens)
    return parser.parse()


def write_vdf(data: Mapping[str, Any]) -> str:
    lines: list[str] = []
    _write_mapping(data, lines, 0)
    return "\n".join(lines) + "\n"


def _tokenize(text: str) -> Iterator[str]:
    i = 0
    length = len(text)
    while i < length:
        char = text[i]
        if char.isspace():
            i += 1
            continue
        if char == "/" and i + 1 < length and text[i + 1] == "/":
            i += 2
            while i < length and text[i] not in "\r\n":
                i += 1
            continue
        if char in "{}":
            yield char
            i += 1
            continue
        if char == '"':
            i += 1
            value: list[str] = []
            while i < length:
                char = text[i]
                if char == "\\" and i + 1 < length:
                    i += 1
                    escaped = text[i]
                    if escaped == "n":
                        value.append("\n")
                    elif escaped == "t":
                        value.append("\t")
                    else:
                        value.append(escaped)
                    i += 1
                    continue
                if char == '"':
                    i += 1
                    break
                value.append(char)
                i += 1
            else:
                raise VdfParseError("unterminated quoted string")
            yield "".join(value)
            continue

        start = i
        while i < length and not text[i].isspace() and text[i] not in "{}":
            i += 1
        yield text[start:i]


class _Parser:
    def __init__(self, tokens: list[str]):
        self._tokens = tokens
        self._pos = 0

    def parse(self) -> dict[str, Any]:
        data = self._parse_mapping()
        if self._pos != len(self._tokens):
            token = self._tokens[self._pos]
            raise VdfParseError(f"unexpected token: {token!r}")
        return data

    def _parse_mapping(self) -> dict[str, Any]:
        data: dict[str, Any] = {}
        while self._pos < len(self._tokens):
            if self._peek() == "}":
                break
            key = self._next()
            if key in "{}":
                raise VdfParseError(f"unexpected token: {key!r}")
            value = self._next()
            if value == "{":
                data[key] = self._parse_mapping()
                self._expect("}")
            elif value == "}":
                raise VdfParseError(f"missing value for key: {key!r}")
            else:
                data[key] = value
        return data

    def _peek(self) -> str:
        return self._tokens[self._pos]

    def _next(self) -> str:
        if self._pos >= len(self._tokens):
            raise VdfParseError("unexpected end of file")
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    def _expect(self, expected: str) -> None:
        token = self._next()
        if token != expected:
            raise VdfParseError(f"expected {expected!r}, got {token!r}")


def _write_mapping(data: Mapping[str, Any], lines: list[str], indent: int) -> None:
    prefix = "\t" * indent
    for key, value in data.items():
        if isinstance(value, Mapping):
            lines.append(f'{prefix}"{_escape(str(key))}"')
            lines.append(f"{prefix}{{")
            _write_mapping(value, lines, indent + 1)
            lines.append(f"{prefix}}}")
        else:
            lines.append(f'{prefix}"{_escape(str(key))}" "{_escape(str(value))}"')


def _escape(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\t", "\\t")
    )
