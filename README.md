# Sign-in investigation lab

Investigate a simulated account takeover using a browser dashboard and synthetic sign-in records. Improve a Python detection rule and measure the effect on missed incidents and false alarms. The dashboard and tests use Python 3.12 and its standard library.

## Open the lab in Codespaces

1. Put the extracted files in the root of a private GitHub repository. Include `.devcontainer`, `.github`, and `.gitignore` when you commit them.
2. In the repository, select **Code → Codespaces → Create codespace**. The development container starts the dashboard on port `8000`. Open the forwarded URL from the **Ports** tab and keep its visibility **Private**.
3. GitHub Actions runs after each push. To run it manually, select **Actions → Lab evidence → Run workflow**. The manual control appears after the workflow is on the default branch.

If the dashboard is unavailable, run `bash .devcontainer/start-dashboard.sh` from the Codespace terminal. The startup log is at `/tmp/sign-in-lab.log`.

## Investigate and score

1. Use the dashboard to identify suspicious successful sign-ins. For each one, record the event ID, the account, the preceding failures, and any activity that followed. Try this before opening the labels or score report.
2. Read the starter rule in `lab/detection.py`. It flags a success after three failures for the same account and source in ten minutes.
3. Run the commands below to see which incidents the rule caught and where it made mistakes. Revise the rule and use precision and recall to compare versions. Each score describes this synthetic dataset.

```sh
python3 -m lab evaluate
python3 -m unittest discover -s tests -v
```

## Share the evidence with an agent

Open **Actions → Lab evidence → a workflow run → Artifacts → lab-evidence**. The archive contains `events.jsonl`, the synthetic truth labels in `labels.json`, the scored alerts in `detection-report.json`, and the test transcript in `tests.txt`. The workflow uploads available files even when a test fails and retains them for 14 days. This is one evidence snapshot per run.

For an agent with an authorized GitHub connection, restrict its access to this lab repository and grant read access to Actions artifacts. Grant read access to repository contents as well if you want it to review `lab/detection.py`. The agent can download the archive with its own authorized GitHub session or you can attach the archive to its chat.

```sh
gh run download RUN_ID --repo OWNER/sign-in-lab --name lab-evidence --dir lab-evidence
```

An example review prompt is “Using the lab evidence, check my incident timeline against event IDs. Explain each false alarm and missed incident, then suggest one detection change and a test for it.”

Use the repository artifact for agent access. The private Codespaces port is for your browser session.

[Create a Codespace](https://docs.github.com/en/codespaces/developing-in-a-codespace/creating-a-codespace-for-a-repository) · [Download workflow artifacts](https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts) · [Actions artifact API permissions](https://docs.github.com/en/rest/actions/artifacts)
