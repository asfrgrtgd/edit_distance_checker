#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Dict, Iterable


ENTRY_PATTERN = re.compile(r"\*\*ID:\s*(\d+)\*\*\s*(.+?)(?=\n\n\d+\.\s+\*\*ID:|\Z)", re.S)


def load_result_json(path: Path) -> Dict[int, str]:
	with path.open("r", encoding="utf-8") as handle:
		raw = json.load(handle)
	mapping: Dict[int, str] = {}
	for entry in raw.values():
		try:
			number = int(entry["case_number"])
			text = entry["transcribed_text"]
		except (KeyError, TypeError, ValueError) as exc:
			raise ValueError(f"Invalid entry in {path}: {entry}") from exc
		mapping[number] = text
	return mapping


def load_sample_markdown(path: Path) -> Dict[int, str]:
	content = path.read_text(encoding="utf-8")
	matches = ENTRY_PATTERN.finditer(content)
	mapping: Dict[int, str] = {}
	for match in matches:
		identifier = int(match.group(1))
		text = match.group(2).strip()
		mapping[identifier] = text
	return mapping


def normalize_text(text: str) -> str:
	collapsed = ''.join(text.split())
	normalized = unicodedata.normalize("NFKC", collapsed)
	return ''.join(
		ch for ch in normalized if not unicodedata.category(ch).startswith('P')
	)


def normalize_mapping(mapping: Dict[int, str]) -> Dict[int, str]:
	return {key: normalize_text(value) for key, value in mapping.items()}


def levenshtein_distance(left: str, right: str) -> int:
	if left == right:
		return 0
	if not left:
		return len(right)
	if not right:
		return len(left)
	previous = list(range(len(right) + 1))
	for i, lch in enumerate(left, start=1):
		current = [i]
		for j, rch in enumerate(right, start=1):
			insertion = current[j - 1] + 1
			deletion = previous[j] + 1
			substitution = previous[j - 1] + (lch != rch)
			current.append(min(insertion, deletion, substitution))
		previous = current
	return previous[-1]


def compute_distances(sample: Dict[int, str], reference: Dict[int, str]) -> Dict[int, Dict[str, int]]:
	distances: Dict[int, Dict[str, int]] = {}
	for case_number, sample_text in sorted(sample.items()):
		ref_text = reference.get(case_number)
		if ref_text is None:
			continue
		distance = levenshtein_distance(sample_text, ref_text)
		distances[case_number] = {
			'distance': distance,
			'sample_length': len(sample_text),
			'reference_length': len(ref_text),
		}
	return distances


def export_sample(sample: Dict[int, str], path: Path) -> None:
	path.parent.mkdir(parents=True, exist_ok=True)
	serialized = {
		f"case-{case_number}": {
			'case_number': case_number,
			'transcribed_text': text,
		}
		for case_number, text in sorted(sample.items())
	}
	path.write_text(json.dumps(serialized, ensure_ascii=False, indent=2), encoding="utf-8")


def export_distances(distances: Dict[int, Dict[str, int]], path: Path) -> None:
	path.parent.mkdir(parents=True, exist_ok=True)
	serialized = {
		f"case-{case_number}": {'case_number': case_number, **metrics}
		for case_number, metrics in sorted(distances.items())
	}
	path.write_text(json.dumps(serialized, ensure_ascii=False, indent=2), encoding="utf-8")


def export_comparison(sample: Dict[int, str], reference: Dict[int, str], path: Path) -> None:
	path.parent.mkdir(parents=True, exist_ok=True)
	entries = {
		f"case-{case_number}": {
			'case_number': case_number,
			'reference': reference.get(case_number),
			'sample': sample.get(case_number),
		}
		for case_number in sorted(set(reference) | set(sample))
	}
	path.write_text(json.dumps(entries, ensure_ascii=False, indent=2), encoding="utf-8")


def print_distances(distances: Dict[int, Dict[str, int]]) -> None:
	header = f"{'ID':>4} {'Distance':>9} {'SampleLen':>10} {'ResultLen':>10}"
	print(header)
	print('-' * len(header))
	for case_number, metrics in sorted(distances.items()):
		print(
			f"{case_number:>4} {metrics['distance']:>9} {metrics['sample_length']:>10} {metrics['reference_length']:>10}"
		)


def parse_args(argv: Iterable[str]) -> argparse.Namespace:
	parser = argparse.ArgumentParser(
		description=(
			"Normalize transcriptions and compute Levenshtein distances per ID."
		)
	)
	parser.add_argument(
		'--result',
		type=Path,
		default=Path('data/reference/result.json'),
		help='Path to the reference JSON file (default: data/reference/result.json).',
	)
	parser.add_argument(
		'--sample',
		type=Path,
		default=Path('data/sample/サンプルデータ.md'),
		help='Path to the sample markdown file (default: data/sample/サンプルデータ.md).',
	)
	parser.add_argument(
		'--export-sample',
		type=Path,
		help='Optional path to export the normalized sample data as JSON.',
	)
	parser.add_argument(
		'--output',
		type=Path,
		help='Optional path to write distances as JSON.',
	)
	parser.add_argument(
		'--comparison',
		type=Path,
		help='Optional path to write a reference/sample comparison JSON.',
	)
	return parser.parse_args(list(argv))


def main(argv: Iterable[str] | None = None) -> int:
	args = parse_args(argv or sys.argv[1:])
	try:
		reference_raw = load_result_json(args.result)
	except Exception as exc:
		print(f"Failed to load reference data: {exc}", file=sys.stderr)
		return 1
	try:
		sample_raw = load_sample_markdown(args.sample)
	except Exception as exc:
		print(f"Failed to load sample data: {exc}", file=sys.stderr)
		return 1
	reference_normalized = normalize_mapping(reference_raw)
	sample_normalized = normalize_mapping(sample_raw)
	distances = compute_distances(sample_normalized, reference_normalized)
	if args.export_sample:
		export_sample(sample_normalized, args.export_sample)
	if args.output:
		export_distances(distances, args.output)
	if args.comparison:
		export_comparison(sample_normalized, reference_normalized, args.comparison)
	print_distances(distances)
	missing_in_sample = sorted(set(reference_normalized).difference(sample_normalized))
	if missing_in_sample:
		print(
			"\nIDs present in reference but missing in sample:",
			', '.join(map(str, missing_in_sample)),
		)
	return 0


if __name__ == '__main__':
	raise SystemExit(main())
