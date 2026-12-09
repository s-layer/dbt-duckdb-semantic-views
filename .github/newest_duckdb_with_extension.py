"""Print the newest stable duckdb release that has a semantic_views build.

The community registry serves one semantic_views build per DuckDB release, and only
once it has been built, so the newest duckdb on PyPI can briefly have none. This walks
the stable (X.Y.Z, not yanked) releases newest first and prints the first whose
linux_amd64 binary exists. Only a 404 (what the registry answers for a missing build)
means "not built yet"; any other answer fails the run, so a registry outage can't
silently test an older release.
"""

import json
import re
import sys
import urllib.error
import urllib.request

PYPI = "https://pypi.org/pypi/duckdb/json"
BINARY = "https://community-extensions.duckdb.org/v{}/linux_amd64/semantic_views.duckdb_extension.gz"


def key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def main() -> int:
    with urllib.request.urlopen(PYPI, timeout=30) as response:
        releases = json.load(response)["releases"]
    stable = sorted(
        (
            version
            for version, files in releases.items()
            if re.fullmatch(r"\d+\.\d+\.\d+", version)
            and files
            and not any(f.get("yanked") for f in files)
        ),
        key=key,
        reverse=True,
    )
    for version in stable:
        # The CDN answers 403 to urllib's default User-Agent.
        request = urllib.request.Request(
            BINARY.format(version), method="HEAD", headers={"User-Agent": "curl/8"}
        )
        try:
            with urllib.request.urlopen(request, timeout=30):
                pass
        except urllib.error.HTTPError as error:
            if error.code == 404:
                print(f"duckdb {version}: no semantic_views build yet", file=sys.stderr)
                continue
            raise
        print(f"duckdb {version}: semantic_views build found", file=sys.stderr)
        print(version)
        return 0
    print("no stable duckdb release has a semantic_views build", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
