import json
import unittest
from unittest.mock import patch
from bridge import server as s


def gem(text, reason="STOP"):
    return {
        "candidates": [{"finishReason": reason, "content": {"parts": [{"text": text}]}}]
    }


class Responses(unittest.TestCase):
    def test_report(self):
        for raw in ('("text":"Oi")', '{"text":"Oi"}'):
            self.assertEqual(s.decode(gem(raw), "gemini")["texto"], "Oi")

    def test_code(self):
        for raw in (
            'Olha: ["a"] é uma lista',
            'Aqui: {"text":"Oi"}',
            '{"x":2}',
            "abra [a] {b}",
        ):
            self.assertEqual(s.decode(gem(raw), "gemini")["texto"], raw)

    def test_blocked(self):
        with self.assertRaises(ValueError):
            s.decode(gem("ok", "SAFETY"), "gemini")

    def test_probe(self):
        cfg = s.configure(dict(provider="gemini", api_key="fake"))
        with patch.object(s, "fetch", return_value=gem("OK", "SAFETY")) as f:
            self.assertEqual(s.probe(cfg), s.tr("err_invalid"))
            f.assert_called_once()

    def test_partial(self):
        with self.assertRaises(ValueError):
            s.decode(gem('{"text":"unfinished'), "gemini")
        self.assertEqual(
            s.decode(gem('{"lines":[{"text":"first"},{"text":"bad'), "gemini")["texto"],
            "first",
        )


def example(group, field, code):
    def test(self):
        text = json.dumps({group: [{field: "oi", code: "1hua"}]})
        for value in [text, json.dumps(text), "```json\n" + text + "\n```"]:
            data = gem(value)
            data["candidates"][0]["content"]["parts"] = [
                {"text": "secret", "thought": True},
                {"text": value[:6]},
                {"text": value[6:]},
            ]
            self.assertEqual(
                s.decode(data, "gemini"), dict(texto="oi", expressao="1hua")
            )

    return test


for group in s.GROUPS:
    for field in s.TEXT_FIELDS:
        for code in s.CODES:
            setattr(
                Responses,
                "test_" + group + "_" + field + "_" + code,
                example(group, field, code),
            )


class Malformed(unittest.TestCase):
    def test_fragments(self):
        for text in (
            '{"text"',
            '{"lines": [ {"text":',
            '("text":"oops"',
            '["unfinished',
            '{"text":""}',
            '{"text":"Ok"} {"text":',
        ):
            with self.subTest(text=text), self.assertRaises(ValueError):
                s.decode(gem(text), "gemini")

    def test_multipart(self):
        data = {
            "choices": [
                {
                    "message": {
                        "content": [
                            {"type": "reasoning", "text": "hidden"},
                            {"type": "text", "text": '[{"text":'},
                            {"type": "text", "text": '"Hola"}]'},
                        ]
                    }
                }
            ]
        }
        self.assertEqual(s.decode(data, "openai-compat")["texto"], "Hola")

    def test_adjacent(self):
        self.assertEqual(
            s.decode(gem('{"text":"Hello"}\n{"texto":"world"}'), "gemini")["texto"],
            "Hello\nworld",
        )

    def test_thought(self):
        data = gem("OK")
        data["candidates"][0]["content"]["parts"][0]["thought"] = True
        with self.assertRaises(ValueError):
            s.decode(data, "gemini")
