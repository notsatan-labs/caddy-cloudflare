#!/usr/bin/env bash
set -euo pipefail
image=$1
expected_caddy=$2
expected_module=$3

# Verify the compiled Caddy and Cloudflare module versions before publication.
version=$(docker run --rm "$image" caddy version)
if [[ ! "$version" =~ (^|[[:space:]])v?${expected_caddy//./\.}([[:space:]]|$) ]]; then
  printf 'Unexpected Caddy version: %s\n' "$version" >&2
  exit 1
fi
modules=$(docker run --rm "$image" caddy list-modules --versions)
if ! awk -v version="$expected_module" '$1 == "dns.providers.cloudflare" && $2 == version { found = 1 } END { exit !found }' <<<"$modules"; then
  printf 'Cloudflare module or version missing:\n%s\n' "$modules" >&2
  exit 1
fi

# Validate a wildcard configuration with a dummy token; no DNS requests are made.
printf '%s\n' '*.example.com {' $'\ttls {' $'\t\tdns cloudflare {env.CF_API_TOKEN}' $'\t}' $'\trespond "ok"' '}' |
  docker run --rm -i -e CF_API_TOKEN=0123456789abcdefghijklmnopqrstuvwxyzABCD "$image" caddy validate --config - --adapter caddyfile
