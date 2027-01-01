#!/usr/bin/env python3

"""
Resolve stable upstream image and module tags for the workflows.
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request

HUB = "https://hub.docker.com/v2/namespaces/library/repositories/caddy/tags"
GITHUB = "https://api.github.com"
VERSION = re.compile(r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
MODULE = re.compile(r"^v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")
PLATFORMS = {("linux", "amd64"), ("linux", "arm64")}


def request(url, *, missing_ok=False):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "caddy-cloudflare-ci",
    }

    if url.startswith(GITHUB + "/") and os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    try:
        with urllib.request.urlopen(
            urllib.request.Request(url, headers=headers), timeout=15
        ) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404 and missing_ok:
            return None
        raise RuntimeError(
            f"{url}: HTTP {error.code}: {error.read().decode(errors='replace')}"
        ) from error


def version_key(name, pattern):
    """
    Matches each 'version' against regex, versions like `2.11.0-rc1` are ignored
    directly. Normal / expected versions like "2.9.9" are broken down to a tuple
    like `(2, 9, 9)`
    """

    match = pattern.fullmatch(name)
    return tuple(map(int, match.groups())) if match else None


def stable_max(names, pattern):
    """
    Select the highest version from upstream tags. Start with creating a tuple of
    `version_key`(s) and its original string: ((2, 10, 0), "2.10.0")

    Since the first key in this tuple is a tuple, the built-in `max` operator can
    be used for a direct comparision. Returns the original string, as the highest
    version found: "2.10.0"
    """

    versions = [
        (key, name) for name in names if (key := version_key(name, pattern)) is not None
    ]

    if not versions:
        raise RuntimeError("No stable version tags found")
    return max(versions)[1]


def image_ready(tag):
    """Check that an image supports both required Linux architectures"""

    images = tag.get("images", [])
    found = {
        (image.get("os"), image.get("architecture"))
        for image in images
        if image.get("status") == "active"
    }

    return PLATFORMS <= found


def caddy_version():
    """
    Find highest stable Caddy version present — validate both release and builder
    are available. If found, return the version number
    """

    # Limit the check to recently updated tags and select the highest stable version.
    page = request(HUB + "?page_size=100&ordering=last_updated")
    version = stable_max((item["name"] for item in page["results"]), VERSION)

    # Fetch and validate that the builder image, as well as the release image are
    # both available. Either image missing would stop us midway
    runtime_tag, builder_tag = version, f"{version}-builder"
    runtime = request(f"{HUB}/{runtime_tag}", missing_ok=True)
    builder = request(f"{HUB}/{builder_tag}", missing_ok=True)

    if (
        not runtime
        or not builder
        or not image_ready(runtime)
        or not image_ready(builder)
    ):
        print(
            f"Caddy {version} images are not available for both platforms; retry later",
            file=sys.stderr,
        )

        return None

    return version


def cf_module_version():
    """
    Find the latest stable Cloudflare module tag
    """

    # GitHub does not guarantee semantic-version order, so inspect every page.
    page = 1
    names = []
    path = f"{GITHUB}/repos/caddy-dns/cloudflare/tags?per_page=100&page"
    while True:
        tags = request(f"{path}={page}")
        names.extend(tag["name"] for tag in tags)
        page += 1

        if len(tags) < 100:
            break  # close loop, we're out of tags at this point

    return stable_max(names, MODULE)


def gh_output(name, value):
    """Print a result and pass it to GitHub Actions when running in CI"""

    print(f"{name}={value}")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as handle:
            handle.write(f"{name}={value}\n")


def main():
    """Resolve versions and decide whether the workflow should build"""

    mode = sys.argv[1] if len(sys.argv) == 2 else ""
    if mode not in ("check", "test"):
        raise SystemExit("Usage: resolve_versions.py check|test")

    version = caddy_version()
    if not version:
        gh_output("build", "false")
        return

    # Release checks skip versions already published; manual tests always build.
    if mode == "check":
        repo = os.environ["GITHUB_REPOSITORY"]
        release = request(
            f"{GITHUB}/repos/{repo}/releases/tags/v{version}", missing_ok=True
        )

        if release:
            gh_output("build", "false")
            return

    gh_output("caddy", version)
    gh_output("caddy_cf", cf_module_version())
    gh_output("build", "true")


if __name__ == "__main__":
    main()
