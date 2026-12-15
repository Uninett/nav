## Scope and purpose

Fixes #<!-- ISSUE-ID -->. Dependent on #<!-- PULL-REQUEST-ID -->. <!-- Reference: https://docs.github.com/en/issues/tracking-your-work-with-issues/linking-a-pull-request-to-an-issue -->

<!-- Add a description of what this PR does and why it is needed. If a linked ticket(s)
fully cover it, you can omit this. -->

<!-- If AI tools did a significant part of the work, we appreciate it if you say so here.
See https://nav.readthedocs.io/en/latest/hacking/hacking.html#ai-contributions -->

<!-- remove things that do not apply -->
### This pull request
* adds/changes/removes a dependency
* changes the database
* changes the API


## Contributor Checklist

Every pull request should have this checklist filled out, no matter how small it is.
Please read [what we expect from a pull request](https://nav.readthedocs.io/en/latest/hacking/hacking.html#pr-expectations)
first. Pull requests that do not follow these guidelines may be closed without a detailed review.

<!-- Add an "X" inside the brackets to confirm -->
<!-- If an item does not apply, strike through the whole item, checkbox included: * ~~[ ] Item text~~ -->
<!-- If you leave an item unchecked for any other reason, please explain why below it. -->

* [ ] Added a changelog fragment for [towncrier](https://nav.readthedocs.io/en/latest/hacking/hacking.html#adding-a-changelog-entry)
* [ ] Can explain every change in this pull request, and will answer review comments myself
* [ ] Added/amended tests for new/changed code
* [ ] Added/changed documentation, following the [guide to writing NAV documentation](https://nav.readthedocs.io/en/latest/hacking/writing-documentation.html)
* [ ] Linted/formatted the code with ruff, easiest by using [pre-commit](https://nav.readthedocs.io/en/latest/hacking/hacking.html#pre-commit-hooks-and-ruff)
* [ ] Wrote commit messages following our [commit message guidelines](https://nav.readthedocs.io/en/latest/hacking/hacking.html#commit-messages)
* [ ] Based this pull request on the [correct upstream branch](https://nav.readthedocs.io/en/latest/hacking/hacking.html#submitting-patches)
* [ ] Created new issues if this PR does not fix the issue completely/there is further work to be done
* [ ] If it's not obvious from a linked issue, described how to interact with NAV in order for a reviewer to observe the effects of this change first-hand (commands, URLs, UI interactions)
* [ ] If this results in changes in the UI: Added screenshots of the before and after, and updated the affected screenshots in the docs
* [ ] If this adds a new Python source code file: Added the [boilerplate header](https://nav.readthedocs.io/en/latest/hacking/hacking.html#python-boilerplate-headers) to that file

<!-- Make this a draft PR if the content is subject to change, cannot be merged or if it is for initial feedback -->
