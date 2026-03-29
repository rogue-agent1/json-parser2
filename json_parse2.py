#!/usr/bin/env python3
"""JSON parser — recursive descent from scratch."""
import sys

class JSONParser:
    def __init__(self, text):
        self.text = text; self.pos = 0
    def parse(self):
        self._skip_ws(); val = self._value()
        self._skip_ws()
        if self.pos < len(self.text): raise ValueError(f"Unexpected char at {self.pos}")
        return val
    def _skip_ws(self):
        while self.pos < len(self.text) and self.text[self.pos] in ' \t\n\r': self.pos += 1
    def _value(self):
        self._skip_ws()
        if self.pos >= len(self.text): raise ValueError("Unexpected end")
        c = self.text[self.pos]
        if c == '"': return self._string()
        if c == '{': return self._object()
        if c == '[': return self._array()
        if c == 't': return self._literal("true", True)
        if c == 'f': return self._literal("false", False)
        if c == 'n': return self._literal("null", None)
        if c in '-0123456789': return self._number()
        raise ValueError(f"Unexpected '{c}' at {self.pos}")
    def _string(self):
        self.pos += 1; start = self.pos; result = []
        while self.pos < len(self.text):
            c = self.text[self.pos]
            if c == '\\': self.pos += 1; result.append(self.text[self.pos]); self.pos += 1; continue
            if c == '"': self.pos += 1; return "".join(result)
            result.append(c); self.pos += 1
        raise ValueError("Unterminated string")
    def _number(self):
        start = self.pos
        if self.text[self.pos] == '-': self.pos += 1
        while self.pos < len(self.text) and self.text[self.pos].isdigit(): self.pos += 1
        if self.pos < len(self.text) and self.text[self.pos] == '.':
            self.pos += 1
            while self.pos < len(self.text) and self.text[self.pos].isdigit(): self.pos += 1
            return float(self.text[start:self.pos])
        return int(self.text[start:self.pos])
    def _object(self):
        self.pos += 1; obj = {}; self._skip_ws()
        if self.text[self.pos] == '}': self.pos += 1; return obj
        while True:
            self._skip_ws(); key = self._string()
            self._skip_ws(); assert self.text[self.pos] == ':'; self.pos += 1
            obj[key] = self._value(); self._skip_ws()
            if self.text[self.pos] == '}': self.pos += 1; return obj
            assert self.text[self.pos] == ','; self.pos += 1
    def _array(self):
        self.pos += 1; arr = []; self._skip_ws()
        if self.text[self.pos] == ']': self.pos += 1; return arr
        while True:
            arr.append(self._value()); self._skip_ws()
            if self.text[self.pos] == ']': self.pos += 1; return arr
            assert self.text[self.pos] == ','; self.pos += 1
    def _literal(self, expected, value):
        if self.text[self.pos:self.pos+len(expected)] == expected:
            self.pos += len(expected); return value
        raise ValueError(f"Expected {expected} at {self.pos}")

if __name__ == "__main__":
    tests = ['{"name": "Alice", "age": 30, "scores": [95, 87, 92]}',
             '[1, 2.5, true, false, null, "hello"]', '{"nested": {"a": [1, {"b": 2}]}}']
    for t in tests:
        result = JSONParser(t).parse()
        print(f"  Input:  {t[:60]}...")
        print(f"  Parsed: {result}\n")
