"""Regression coverage for PR description and validation-state checks."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest


_REPO = Path(__file__).resolve().parent.parent
_CHECKER = _REPO / ".github" / "scripts" / "check-pr-description.js"
_WORKFLOW = _REPO / ".github" / "workflows" / "pr-description-check.yml"
pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="node not on PATH")


def _body(
    *,
    app_ran=False,
    app_not_run=False,
    screenshot=False,
    media="",
    linked_issue="Fixes #5934",
    how_to="Run the focused checker regression tests and inspect their exact assertions.",
):
    return f"""## Summary

This focused change has enough concrete summary detail for the checker.

## Linked Issue

{linked_issue}

## Type of Change

- [x] CI / tooling / configuration

## Checklist

- [x] I searched open issues and open PRs.
- [{'x' if app_ran else ' '}] I actually ran the app and verified the change works end-to-end.
- [{'x' if app_not_run else ' '}] I did not run the app/runtime validation and stated that gap in How to Test.

## How to Test

{how_to}

## Visual / UI changes

- [{'x' if screenshot else ' '}] **Screenshot or short clip** of the running change.

### Screenshots / clips

{media}
"""


def _run_checker(
    files,
    body,
    *,
    missing_labels=(),
    draft=False,
    owner="odysseus-dev",
    repo="odysseus",
):
    harness = r"""
const checkPrDescription = require(process.argv[1]);
const input = JSON.parse(process.argv[2]);
const calls = [];
const listFiles = async () => {};
const listComments = async () => {};

const github = {
  paginate: async (method) => {
    if (method === listFiles) return input.files.map(filename => ({ filename }));
    if (method === listComments) return [];
    throw new Error('unexpected paginated method');
  },
  rest: {
    pulls: { listFiles },
    issues: {
      listComments,
      getLabel: async ({ name }) => {
        if (input.missingLabels.includes(name)) {
          const error = new Error(`missing label: ${name}`);
          error.status = 404;
          throw error;
        }
        return { data: { name } };
      },
      addLabels: async (params) => calls.push({ method: 'addLabels', params }),
      removeLabel: async (params) => calls.push({ method: 'removeLabel', params }),
      createComment: async (params) => calls.push({ method: 'createComment', params }),
      updateComment: async (params) => calls.push({ method: 'updateComment', params }),
      deleteComment: async (params) => calls.push({ method: 'deleteComment', params }),
    },
  },
};
const context = {
  payload: {
    pull_request: {
      number: 42,
      body: input.body,
      draft: input.draft,
    },
  },
  repo: { owner: input.owner, repo: input.repo },
};
const core = {
  warning: (message) => calls.push({ method: 'warning', message }),
  setFailed: (message) => calls.push({ method: 'setFailed', message }),
};

checkPrDescription({ github, context, core })
  .then(() => process.stdout.write(JSON.stringify(calls)))
  .catch((error) => {
    console.error(error);
    process.exitCode = 1;
  });
"""
    payload = json.dumps(
        {
            "files": files,
            "body": body,
            "missingLabels": list(missing_labels),
            "draft": draft,
            "owner": owner,
            "repo": repo,
        }
    )
    proc = subprocess.run(
        ["node", "-e", harness, str(_CHECKER), payload],
        capture_output=True,
        text=True, encoding="utf-8",
        cwd=str(_REPO),
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def _added_labels(calls):
    return {
        call["params"]["labels"][0]
        for call in calls
        if call["method"] == "addLabels"
    }


def _comment(calls):
    comments = [call for call in calls if call["method"] == "createComment"]
    return comments[0]["params"]["body"] if comments else ""


@pytest.mark.parametrize(
    ("files", "body"),
    [
        (["README.md"], _body()),
        (["routes/example.py"], _body(app_ran=True)),
        (
            ["static/js/example.js"],
            _body(
                app_ran=True,
                screenshot=True,
                media="https://github.com/user-attachments/assets/example",
            ),
        ),
    ],
)
def test_complete_expected_state_is_ready(files, body):
    calls = _run_checker(files, body)

    assert _added_labels(calls) == {"ready for review"}
    assert not _comment(calls)
    assert not any(call["method"] == "setFailed" for call in calls)


def test_public_repo_still_requires_linked_issue():
    calls = _run_checker(
        ["README.md"],
        _body(linked_issue="N/A — maintainer integration work"),
    )

    assert any(call["method"] == "setFailed" for call in calls)
    assert "**Linked Issue**" in _comment(calls)
    assert "ready for review" not in _added_labels(calls)


def test_maintainer_preview_accepts_explicit_na_linked_issue():
    calls = _run_checker(
        ["README.md"],
        _body(linked_issue="N/A — maintainer integration work"),
        owner="pewdiepie-archdaemon",
        repo="odysseus-maintainer-preview",
    )

    assert _added_labels(calls) == {"ready for review"}
    assert not _comment(calls)
    assert not any(call["method"] == "setFailed" for call in calls)


def test_maintainer_preview_rejects_ambiguous_non_issue_text():
    calls = _run_checker(
        ["README.md"],
        _body(linked_issue="No tracking needed"),
        owner="pewdiepie-archdaemon",
        repo="odysseus-maintainer-preview",
    )

    assert any(call["method"] == "setFailed" for call in calls)
    assert "**Linked Issue**" in _comment(calls)
    assert "ready for review" not in _added_labels(calls)


def test_ui_checkbox_without_media_still_needs_visual_evidence():
    calls = _run_checker(
        ["static/js/example.js"],
        _body(app_ran=True, screenshot=True),
    )

    assert _added_labels(calls) == {"needs visual evidence"}
    assert "does not contain an actual attachment or link" in _comment(calls)
    assert not any(call["method"] == "setFailed" for call in calls)


def test_ticked_screenshot_box_counts_without_the_template_bolding():
    body = _body(
        app_ran=True,
        screenshot=True,
        media="https://github.com/user-attachments/assets/example",
    ).replace("**Screenshot or short clip**", "Screenshot or short clip")

    calls = _run_checker(["static/js/example.js"], body)

    assert _added_labels(calls) == {"ready for review"}
    assert not _comment(calls)
    assert not any(call["method"] == "setFailed" for call in calls)


def test_media_under_sub_headings_counts_as_visual_evidence():
    media = (
        "#### Before\n"
        '<img alt="before" src="https://github.com/user-attachments/assets/before" />\n\n'
        "#### After\n"
        '<img alt="after" src="https://github.com/user-attachments/assets/after" />'
    )

    calls = _run_checker(
        ["static/js/example.js"],
        _body(app_ran=True, screenshot=True, media=media),
    )

    assert _added_labels(calls) == {"ready for review"}
    assert not _comment(calls)


def test_screenshots_section_still_ends_at_a_sibling_heading():
    media = "### Notes\n\nhttps://github.com/user-attachments/assets/elsewhere"

    calls = _run_checker(
        ["static/js/example.js"],
        _body(app_ran=True, screenshot=True, media=media),
    )

    assert _added_labels(calls) == {"needs visual evidence"}
    assert "does not contain an actual attachment or link" in _comment(calls)


def test_how_to_test_code_block_comments_are_not_headings():
    how_to = (
        "```bash\n"
        "# run the checker regression tests\n"
        "python -m pytest tests/test_pr_description_check.py\n"
        "```"
    )

    calls = _run_checker(["README.md"], _body(how_to=how_to))

    assert _added_labels(calls) == {"ready for review"}
    assert not any(call["method"] == "setFailed" for call in calls)


def test_body_starting_with_a_byte_order_mark_still_finds_summary():
    calls = _run_checker(["README.md"], "\ufeff" + _body())

    assert _added_labels(calls) == {"ready for review"}
    assert not any(call["method"] == "setFailed" for call in calls)


def test_explicit_not_run_is_honest_but_not_ready():
    calls = _run_checker(
        ["services/example.py"],
        _body(app_not_run=True),
    )

    assert _added_labels(calls) == {"needs runtime validation"}
    assert "explicitly reports that app/runtime validation was not performed" in _comment(calls)
    assert "does not prove that a local command ran" in _comment(calls)
    assert not any(call["method"] == "setFailed" for call in calls)


def test_missing_validation_label_fails_soft():
    calls = _run_checker(
        ["services/example.py"],
        _body(app_not_run=True),
        missing_labels=("needs runtime validation",),
    )

    assert "needs runtime validation" not in _added_labels(calls)
    assert any(
        call["method"] == "warning"
        and 'Label "needs runtime validation" does not exist' in call["message"]
        for call in calls
    )
    assert not any(call["method"] == "setFailed" for call in calls)


@pytest.mark.parametrize(
    "filename",
    ("requirements.txt", "requirements-optional.txt"),
)
def test_requirement_manifests_require_runtime_validation(filename):
    calls = _run_checker(
        [filename],
        _body(app_not_run=True),
    )

    assert _added_labels(calls) == {"needs runtime validation"}
    assert not any(
        call["method"] == "addLabels"
        and call["params"]["labels"] == ["ready for review"]
        for call in calls
    )
    assert any(
        call["method"] == "removeLabel"
        and call["params"]["name"] == "ready for review"
        for call in calls
    )
    assert "Changed-file classification: **backend/runtime**." in _comment(calls)


def test_old_template_runtime_pr_is_not_ready_without_attestation():
    calls = _run_checker(
        ["routes/example.py"],
        _body(),
    )

    assert _added_labels(calls) == {"needs runtime validation"}
    assert "App/runtime validation is not author-attested" in _comment(calls)
    assert not any(call["method"] == "setFailed" for call in calls)


def test_conflicting_runtime_attestations_are_not_ready():
    calls = _run_checker(
        ["services/example.py"],
        _body(app_ran=True, app_not_run=True),
    )

    assert _added_labels(calls) == {"needs runtime validation"}
    assert "both checked" in _comment(calls)
    assert not any(
        call["method"] == "addLabels"
        and call["params"]["labels"] == ["ready for review"]
        for call in calls
    )


def test_structurally_invalid_description_still_fails_hard_gate():
    calls = _run_checker(
        ["README.md"],
        "## Summary\nshort\n",
    )

    assert any(call["method"] == "setFailed" for call in calls)
    assert "PR description" in _comment(calls)
    assert "needs work" in _added_labels(calls)
    assert "ready for review" not in _added_labels(calls)


def test_github_workflow_only_change_does_not_require_app_runtime():
    calls = _run_checker(
        [".github/workflows/example.yml"],
        _body(),
    )

    assert _added_labels(calls) == {"ready for review"}
    assert not _comment(calls)
    assert not any(call["method"] == "setFailed" for call in calls)


def test_draft_pr_never_receives_ready_for_review():
    calls = _run_checker(
        ["README.md"],
        _body(),
        draft=True,
    )

    assert "ready for review" not in _added_labels(calls)
    assert any(
        call["method"] == "removeLabel"
        and call["params"]["name"] == "ready for review"
        for call in calls
    )
    assert not any(call["method"] == "setFailed" for call in calls)


def _readonly_workflow():
    # BaseLoader preserves the GitHub Actions key 'on' as a string.
    import yaml

    return yaml.load(_WORKFLOW.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)


def test_readonly_pr_workflow_policy():
    workflow = _readonly_workflow()
    assert set(workflow["on"]) == {"pull_request"}
    assert set(workflow["on"]["pull_request"]["types"]) == {
        "opened", "edited", "synchronize", "reopened", "ready_for_review", "converted_to_draft"
    }
    assert workflow["concurrency"] == {
        "group": "pr-description-${{ github.event.pull_request.number }}",
        "cancel-in-progress": "true",
    }
    assert workflow["permissions"] == {}
    jobs = workflow["jobs"]
    assert set(jobs) == {"check-description", "check-title"}
    assert jobs["check-description"]["permissions"] == {"pull-requests": "read"}
    assert jobs["check-title"]["permissions"] == {}
    import re

    for job in jobs.values():
        assert job["runs-on"] == "ubuntu-latest"
        assert int(job["timeout-minutes"]) <= 5
        assert len(job["steps"]) == 1
        step = job["steps"][0]
        assert re.fullmatch(r"actions/github-script@[0-9a-f]{40}", step["uses"])
        assert set(step) == {"uses", "with"}
        assert set(step["with"]) == {"script"}
        assert "${{" not in step["with"]["script"]


def _run_readonly_job(job, *, body="", title="fix(ci): validate metadata", files=(), api_failure=False):
    script = _readonly_workflow()["jobs"][job]["steps"][0]["with"]["script"]
    harness = r"""
const input = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const calls = [];
const listFiles = () => {};
const github = {
  rest: { pulls: { listFiles } },
  paginate: async (method) => {
    if (method !== listFiles) throw new Error('unexpected API method');
    if (input.apiFailure) throw new Error('SYNTHETIC_PRIVATE_MARKER');
    return input.files.map(filename => ({ filename }));
  }
};
const context = {payload: {pull_request: {number: 42, body: input.body, title: input.title}},
  repo: {owner: 'example-owner', repo: 'example-repo'}};
const core = Object.fromEntries(['error', 'warning', 'info', 'setFailed'].map(
  method => [method, message => calls.push({method, message})]));
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
new AsyncFunction('github', 'context', 'core', input.script)(github, context, core)
  .then(() => process.stdout.write(JSON.stringify(calls)))
  .catch(() => { process.exitCode = 1; });
"""
    proc = subprocess.run(
        ["node", "-e", harness],
        input=json.dumps({"script": script, "body": body, "title": title,
                          "files": list(files), "apiFailure": api_failure}),
        capture_output=True, text=True, encoding="utf-8", cwd=str(_REPO), timeout=30,
    )
    assert proc.returncode == 0, "Workflow script failed in read-only harness"
    return json.loads(proc.stdout)


def test_readonly_description_valid_and_missing_sections():
    good = _run_readonly_job("check-description", body=_body(), files=["README.md"])
    assert not any(c["method"] == "setFailed" for c in good)
    bad = _run_readonly_job("check-description", body="<!-- SYNTHETIC_PRIVATE_MARKER -->")
    assert any(c["method"] == "setFailed" for c in bad)
    assert "SYNTHETIC_PRIVATE_MARKER" not in json.dumps(bad)


def test_readonly_description_requires_issue_and_test_evidence():
    bad = _run_readonly_job("check-description", body=_body(linked_issue="", how_to="short"))
    assert any(c["method"] == "setFailed" for c in bad)
    assert any("Linked Issue" in c["message"] for c in bad)
    assert any("How to Test" in c["message"] for c in bad)


def test_readonly_runtime_and_ui_evidence_remains_advisory():
    calls = _run_readonly_job("check-description", body=_body(app_not_run=True),
                              files=["src/example.py", "static/example.js"])
    assert not any(c["method"] == "setFailed" for c in calls)
    assert any(c["method"] == "warning" and "Runtime evidence" in c["message"] for c in calls)
    assert any(c["method"] == "warning" and "UI evidence" in c["message"] for c in calls)


def test_readonly_metadata_failure_is_redacted():
    calls = _run_readonly_job("check-description", body=_body(), api_failure=True)
    assert any(c["method"] == "setFailed" for c in calls)
    assert "SYNTHETIC_PRIVATE_MARKER" not in json.dumps(calls)


@pytest.mark.parametrize("title, valid", [("fix(ci): validate metadata", True),
    ("SYNTHETIC_PRIVATE_MARKER", False)])
def test_readonly_title_validation_redacts_input(title, valid):
    calls = _run_readonly_job("check-title", title=title)
    assert any(c["method"] == "setFailed" for c in calls) is (not valid)
    assert title not in json.dumps(calls)
