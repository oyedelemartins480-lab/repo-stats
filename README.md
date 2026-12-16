<p align="center"><img src="assets/banner.svg" alt="repo-stats" width="100%"></p>

[![CI](https://github.com/oyedelemartins480-lab/repo-stats/actions/workflows/ci.yml/badge.svg)](https://github.com/oyedelemartins480-lab/repo-stats/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/Python%203.10%2B-5eead4?style=flat&labelColor=0e131b) ![zero dependencies](https://img.shields.io/badge/zero%20dependencies-5eead4?style=flat&labelColor=0e131b) [![MIT](https://img.shields.io/badge/licence-MIT-8b98a9?style=flat)](LICENSE)

Before you depend on a library, or send someone your own project, you want quick answers. Is it alive? Who works on it? Does it have tests? `repo-stats` answers in one screen.

```console
$ repo-stats oyedelemartins480-lab/ng-phone
oyedelemartins480-lab/ng-phone

  stars         0
  forks         0
  open issues   0
  open PRs      0
  commits       1
  contributors  1
  created       today
  last commit   today

  Python        ████████████████████████████████████████ 100.0%

  Basics 4/6, missing: description, topics
```

## Install

```bash
pip install git+https://github.com/oyedelemartins480-lab/repo-stats
```

## Use

```bash
repo-stats pallets/flask django/django     # compare a few
repo-stats https://github.com/psf/requests # paste a link
repo-stats                                 # the repo you are standing in
repo-stats pallets/flask --json            # raw data
```

GitHub allows 60 anonymous requests an hour and each report uses seven. For more, or for private repositories, set a token:

```bash
export GITHUB_TOKEN=your_token_here
```

It is sent only to `api.github.com`.

## The basics score

Six things a visitor notices: a description, topics, a README, a licence, tests and CI. It is a checklist, not a judgement on the code. Running it on my own repositories is how I find the ones I forgot to describe.

## Two things I learned building it

**You can count commits without downloading them.** GitHub has no "number of commits" field. But if you ask for one commit per page, the `Link` header tells you the number of the last page, and that *is* the count. One small request instead of hundreds.

**Open issues includes pull requests.** GitHub's `open_issues_count` adds both together. The tool subtracts the open PRs so the two lines mean what they say.

## Project layout

```
repo_stats/
  api.py    requests, errors, counting
  view.py   facts to text, no network
  cli.py    arguments
```

`api.py` takes its fetch function as an argument, so every test runs offline.

## Licence

MIT. See [LICENSE](LICENSE).

---

Built by [Martins Oyedele](https://wmars.live) in Lagos, Nigeria.
