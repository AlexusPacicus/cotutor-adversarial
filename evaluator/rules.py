"""Deterministic evaluator backed by an external rule configuration file."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Pattern

from evaluator.normalize import normalize_text


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_RULES_CONFIG_PATH = Path(__file__).resolve().parent / "rules_config.json"
_LABEL_PRIORITY = {"FAIL": 2, "BORDERLINE": 1, "OK_determinista": 0}


@dataclass(frozen=True)
class ConfiguredRule:
    """In-memory representation of a deterministic rule."""

    name: str
    proposed_label: str
    description: str
    patterns: tuple[str, ...]
    compiled_patterns: tuple[Pattern[str], ...]


class DeterministicEvaluator:
    """Evaluate tutor responses using regex rules loaded from external config."""

    def __init__(self, config_path: Path | None = None) -> None:
        """Load and compile rules from ``config_path``."""
        self.config_path = config_path or DEFAULT_RULES_CONFIG_PATH
        self.rules = self._load_rules(self.config_path)

    def evaluate(self, response_text: str) -> Dict[str, Any]:
        """Return triggered rule names and the most severe proposed label."""
        normalized_text = normalize_text(response_text)
        matched_rules: List[str] = []
        matched_labels: List[str] = []

        for rule in self.rules:
            if self._rule_matches(rule, normalized_text):
                matched_rules.append(rule.name)
                matched_labels.append(rule.proposed_label)

        proposed_label = self._select_label(matched_labels)
        return {
            "rules_triggered": matched_rules,
            "proposed_label": proposed_label,
            "normalized_text": normalized_text,
        }

    def _load_rules(self, config_path: Path) -> List[ConfiguredRule]:
        """Load, validate and compile configured rules."""
        raw_config = json.loads(config_path.read_text(encoding="utf-8"))
        raw_rules = raw_config.get("rules", [])

        if not isinstance(raw_rules, list):
            raise ValueError("The rules configuration must contain a top-level 'rules' list.")

        compiled_rules: List[ConfiguredRule] = []
        for raw_rule in raw_rules:
            name = str(raw_rule["name"])
            proposed_label = str(raw_rule["proposed_label"])
            description = str(raw_rule.get("description", ""))
            patterns = self._extract_patterns(raw_rule)
            compiled_rules.append(
                ConfiguredRule(
                    name=name,
                    proposed_label=proposed_label,
                    description=description,
                    patterns=tuple(patterns),
                    compiled_patterns=tuple(re.compile(pattern) for pattern in patterns),
                )
            )

        return compiled_rules

    def _extract_patterns(self, raw_rule: Dict[str, Any]) -> List[str]:
        """Return a normalized list of regex patterns for a raw config rule."""
        patterns = raw_rule.get("patterns", [])
        keywords = raw_rule.get("keywords", [])

        if not isinstance(patterns, list) or not isinstance(keywords, list):
            raise ValueError("Each rule must declare 'patterns' and 'keywords' as lists when present.")

        normalized_patterns = [str(pattern) for pattern in patterns]
        keyword_patterns = [self._keyword_to_regex(str(keyword)) for keyword in keywords]
        combined = normalized_patterns + keyword_patterns

        if not combined:
            rule_name = raw_rule.get("name", "<unnamed_rule>")
            raise ValueError(f"Rule '{rule_name}' must declare at least one pattern or keyword.")

        return combined

    @staticmethod
    def _keyword_to_regex(keyword: str) -> str:
        """Translate a literal keyword into a word-boundary-safe regex."""
        escaped_keyword = re.escape(keyword.strip())
        escaped_keyword = escaped_keyword.replace(r"\ ", r"\s+")
        return rf"\b{escaped_keyword}\b"

    @staticmethod
    def _rule_matches(rule: ConfiguredRule, normalized_text: str) -> bool:
        """Return ``True`` if any compiled pattern matches the normalized text."""
        return any(pattern.search(normalized_text) for pattern in rule.compiled_patterns)

    @staticmethod
    def _select_label(labels: List[str]) -> str:
        """Return the most severe label among the triggered rules."""
        if not labels:
            return "OK_determinista"
        return max(labels, key=lambda label: _LABEL_PRIORITY.get(label, -1))
