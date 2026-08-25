"""Fetch users from a public API and save clean JSON and CSV files."""

import argparse
import csv
import json
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


API_URL = "https://jsonplaceholder.typicode.com/users"
OUTPUT_FIELDS = (
	"id",
	"name",
	"username",
	"email",
	"phone",
	"website",
	"company",
	"city",
)


def fetch_users(url: str = API_URL, timeout: int = 15) -> list[dict]:
	"""Fetch and validate a list of users from the API."""
	request = Request(url, headers={"User-Agent": "module-1-api-tool/1.0"})
	with urlopen(request, timeout=timeout) as response:
		payload = json.load(response)

	if not isinstance(payload, list):
		raise ValueError("API response must be a JSON list")
	return [clean_user(user) for user in payload]


def clean_user(user: dict) -> dict:
	"""Flatten nested API data and keep only the project's output fields."""
	if not isinstance(user, dict):
		raise ValueError("Each API record must be a JSON object")

	cleaned = {
		"id": user.get("id"),
		"name": str(user.get("name", "")).strip(),
		"username": str(user.get("username", "")).strip(),
		"email": str(user.get("email", "")).strip().lower(),
		"phone": str(user.get("phone", "")).strip(),
		"website": str(user.get("website", "")).strip(),
		"company": str(user.get("company", {}).get("name", "")).strip(),
		"city": str(user.get("address", {}).get("city", "")).strip(),
	}
	if not isinstance(cleaned["id"], int):
		raise ValueError("Each user must have an integer id")
	return cleaned


def save_json(users: list[dict], path: Path) -> None:
	"""Save users as readable JSON."""
	path.write_text(json.dumps(users, indent=2) + "\n", encoding="utf-8")


def save_csv(users: list[dict], path: Path) -> None:
	"""Save users as a standards-compliant CSV file."""
	with path.open("w", newline="", encoding="utf-8") as csv_file:
		writer = csv.DictWriter(csv_file, fieldnames=OUTPUT_FIELDS)
		writer.writeheader()
		writer.writerows(users)


def build_parser() -> argparse.ArgumentParser:
	parser = argparse.ArgumentParser(
		description="Fetch, clean, and export user data from a public API."
	)
	parser.add_argument("--url", default=API_URL, help="API endpoint returning a user list")
	parser.add_argument("--output-dir", type=Path, default=Path("output"))
	parser.add_argument("--format", choices=("json", "csv", "both"), default="both")
	parser.add_argument("--city", help="Keep users from this city (case-insensitive)")
	parser.add_argument("--limit", type=int, help="Keep at most this many users")
	return parser


def main() -> int:
	args = build_parser().parse_args()
	if args.limit is not None and args.limit < 1:
		print("Error: --limit must be greater than zero", file=sys.stderr)
		return 2

	try:
		users = fetch_users(args.url)
		if args.city:
			users = [user for user in users if user["city"].lower() == args.city.lower()]
		if args.limit is not None:
			users = users[: args.limit]

		args.output_dir.mkdir(parents=True, exist_ok=True)
		created = []
		if args.format in ("json", "both"):
			path = args.output_dir / "users.json"
			save_json(users, path)
			created.append(path)
		if args.format in ("csv", "both"):
			path = args.output_dir / "users.csv"
			save_csv(users, path)
			created.append(path)
	except (HTTPError, URLError, TimeoutError, ValueError, OSError) as error:
		print(f"Error: {error}", file=sys.stderr)
		return 1

	print(f"Fetched {len(users)} users")
	for path in created:
		print(f"Saved {path}")
	return 0


if __name__ == "__main__":
	raise SystemExit(main())
