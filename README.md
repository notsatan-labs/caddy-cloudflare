# caddy-cloudflare

Caddy Docker image with the [Cloudflare DNS](https://github.com/caddy-dns/cloudflare) module. Publishes automated updates to Docker.

Checkout the [Architecture Doc](docs/Architecture.md) for more details.

## Initial Setup

This section is intended to help developers and contributors get a working copy of
`caddy-cloudflare` on their end.

```sh
git clone https://github.com/notsatan-labs/caddy-cloudflare.git
cd caddy-cloudflare
```

## Local Development

### Setting up `pre-commit`

For a watered-down explanation, [pre-commit][pre-commit] hooks are an abstraction over
[git-hooks][githooks], allowing you to define a series of commands (or checks), that
would be automatically run every time you use the `git commit` command.

The pre-commit hooks used by `caddy-cloudflare` are located within the
[`.pre-commit-config.yaml`][precommit-config] file. These hooks are configured to run;

 - Syntax checks for JSON, YAML, and XML files
 - Checks for merge conflicts, and possible leaks of private keys
 - File formatters - whitespace trimming, end-of-file fixers
 - Checks for executable scripts
 - JSON formatters

Install pre-commit using the [official instructions][pre-commit], then install the hooks:

```sh
pre-commit install
pre-commit install --hook-type pre-push
```

**Note**: pre-commit 4.7.0 requires [Python][python-install] 3.11 or newer and
[pip][pip-install].

These commands attach the hooks to Git so checks run before commits and pushes.

### Using `pre-commit`

The [previous section](#setting-up-pre-commit) guided you to install pre-commit, ensuring
pre-commit runs implicitly *before ***every*** commit*.

However, if needed, you can use the `run` command to forcibly run `pre-commit` on all
staged files (i.e. files in staging area in git).

To manually run pre-commit on all files (including unstaged files), use

```sh
pre-commit run --all-files
```


## Releases

You can check out a list of previous releases on the [GitHub Releases][github-releases]
page. Releases follow the upstream Caddy version; their notes identify the Cloudflare
module version used in the build.

## Credits

<div align="center"><br>

`caddy-cloudflare` is adapted from a template generated using [`go-template`][go-template-link]

[![go-template](https://img.shields.io/badge/go--template-black?style=for-the-badge&logo=go)][go-template-link]

</div>

[project-license]: ./LICENSE
[github-releases]: ../../releases
[precommit-config]: ./.pre-commit-config.yaml
[pre-commit]: https://pre-commit.com
[githooks]: https://git-scm.com/docs/githooks
[python-install]: https://www.python.org/downloads
[pip-install]: https://pip.pypa.io/en/stable/installation
[go-template-link]: https://github.com/notsatan/go-template
