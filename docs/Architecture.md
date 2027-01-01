# Architecture: Caddy with Cloudflare DNS

Simple walk-through of why this exists, and what we're trying to do over here.

## Purpose

Publish a Docker image containing the latest stable official Caddy release and the
Cloudflare DNS module. Caddy can then resolve ACME DNS-01 challenges, including
wildcard certificate issuance. Automate this entire process to run on a cadence

## Release policy

- Check the official Caddy Docker image daily for a new stable version. Aim for
  a no-change run under 30 seconds.
- A new Caddy image version triggers a build. Select the latest stable
  `caddy-dns/cloudflare` version tag at build time.
- Updates to `caddy-dns/cloudflare` module will not trigger a release, instead,
  the latest version available would be picked up when a release for mainline
  Caddy image is detected.
- Publish AMD64 and ARM64 images under the same Docker Hub tags. Version the
  project release following Caddy, record both upstream versions and the image
  digest in release notes. Update `latest` only after successful checks.
- If an image is not yet available, skip without publishing and retry later.
- A failed build or test must not replace the last successful image. A manual
  rebuild and its behavior for an already-published version need a deliberate
  policy before implementation.

## Checks and trust boundaries

- Build each platform and verify the actual Caddy version and the presence of
  `dns.providers.cloudflare` before publishing. Validate a sample Caddyfile.
- Maintainers review PR code before manually triggering a test run for a PR or
  commit. PR tests do not publish and do not receive publishing credentials.
- Release automation runs trusted default-branch code and repeats the checks
  before receiving or using Docker Hub credentials. GitHub Actions failure
  notifications are sufficient initially; no Discord integration is planned.
- Dependabot checks GitHub Actions weekly. Workflow changes merged without a
  new Caddy version do not by themselves trigger a release.

## Deployment assumptions

Users supply their own zone-scoped Cloudflare token, at runtime and persist
Caddy's data directory. A wildcard cert covers one subdomain level; it does
does not cover the zone apex or deeper names automatically.
