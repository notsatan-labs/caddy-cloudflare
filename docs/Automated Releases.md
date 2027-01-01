# Image releases

Simple walk-through of how we build and publish Caddy with the Cloudflare module.

## Setup

- Add GitHub Actions secrets `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`, and
  `DOCKER_REPOSITORY`.
- The Docker PAT needs access to push to the Docker Hub repository.
- Optionally set the `DOCKERHUB_NAMESPACE` repository variable.
- Allow the workflow to create GitHub releases and delete its temporary artifacts.

## Release Flow

- Check for a new Caddy release image daily at 06:30 UTC, or run **Release Image**
  manually on the default branch.
- If a GitHub release already exists for that Caddy version, skip the build.
- Otherwise, select the latest stable Cloudflare module tag and build both AMD64
  and ARM64 images.
- Verify both images before publishing. Push the tested images to Docker Hub
  under the full Caddy version and `latest` tags, then create a GitHub release.
- Generate release notes from [the template](../.github/release-notes.md),
  recording both upstream versions and the multi-platform image digest.

## Testing and Cleanup

- Review PR code before manually running **Test image build** with a PR number or
  commit SHA. It builds and checks both architectures without publishing.
- The manual test uses `build.yml` from the selected workflow branch. Supplying a
  PR number or commit SHA checks out that code, but does not test changes to the
  reusable workflow itself.
- Release builds use temporary GitHub artifacts to pass tested images to the
  publish job. Cleanup deletes artifacts from the release run; one-day retention
  is the fallback if cleanup cannot run.
- Docker Hub staging tags may remain after publication. If a release fails, rerun
  the whole workflow to rebuild both images and retry publication.
