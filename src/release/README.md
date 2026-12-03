## How to Prepare a Release for the Python SDK

Before running these scripts, make sure that you have write permissions to the Python SDK repository.

Run this make command to install all dependencies required for the Python SDK release process.
```
make release/install-dependencies
```

Step 1. Make any changes to the SDK as required on a feature branch or main branch.
NOTE: If ran on a main branch, a release branch will be created.

Step 2. Go to the root of the repo and run 
```
make prep-release
```
Follow the scripts instructions and the release has now been prepped.

Step 3. Ensure that the correct files have been updated - i.e. version/build files, release-notes has been updated. Check the latest commit on the branch to see your changes.

Step 4. Open a PR for the release branch and merge it. Merge into `beta` for a beta release, or `main` for a stable release.

## How to Publish a Release

The SDK is published to PyPI by the [Publish to PyPI (trusted publishing)](../../.github/workflows/publish-pypi.yml) workflow. It authenticates to PyPI with OIDC, so no PyPI token is needed, and PyPI attaches an attestation to each file.

### Before you start

- Merge the release PR first (Step 4 above).
- Run the workflow from the branch you merged into, never from the `rc/...` or `sdk-core/...` branch. The `pypi` environment only allows `main`, `beta` and `release/*`.
- The workflow publishes the version already in `version.py`. It fails if that version doesn't match the channel (`0.4.0b1` for beta, `0.4.0` for stable) or is already on PyPI. It doesn't bump versions or commit.

### Inputs

| Input | Beta release | Stable release |
| --- | --- | --- |
| Use workflow from | `beta` | `main` |
| Release channel | `beta` | `stable` |
| Dry run | Checked for the first run, unchecked for the real publish | Checked for the first run, unchecked for the real publish |

### Option 1: Run it from the GitHub UI

1. Go to [Actions → Publish to PyPI (trusted publishing)](https://github.com/1Password/onepassword-sdk-python/actions/workflows/publish-pypi.yml) → **Run workflow**, pick the branch and set the inputs above. **Dry run** is checked by default.
2. **Check the dry run.** The **Build** job builds the wheels and sdist, checks that every expected file is there with the right platform tag and native library, and runs `twine check`. Its summary lists the files. The built files are attached to the run as the `dist` artifact. Nothing is published, and the publish and GitHub release jobs are skipped.
3. **Run it again with Dry run unchecked.**
4. **Get the run approved.** The **Publish to PyPI** job waits for approval on the `pypi` environment. Someone in `1Password/open-source` other than you approves it with **Review deployments** on the run page. You can't approve your own run.
5. **The GitHub release job runs on its own** after the publish. It creates the `v<version>` tag and the GitHub release from `src/release/RELEASE-NOTES`. Beta versions are marked as pre-releases.

### Option 2: Run it from the CLI

Same workflow and inputs. The approval still has to be done by a reviewer in GitHub.

```bash
# Dry run of a beta release (set --ref main -f channel=stable for a stable release)
gh workflow run publish-pypi.yml --repo 1Password/onepassword-sdk-python --ref beta \
  -f channel=beta -f dry_run=true

# Find the run and follow it
gh run list --repo 1Password/onepassword-sdk-python --workflow publish-pypi.yml --limit 1
gh run watch <run-id> --repo 1Password/onepassword-sdk-python

# Real publish, after the dry run looks right
gh workflow run publish-pypi.yml --repo 1Password/onepassword-sdk-python --ref beta \
  -f channel=beta -f dry_run=false
```

### Confirm the release

- The [PyPI release history](https://pypi.org/project/onepassword-sdk/#history) shows the new version, with 26 files (25 wheels and the sdist).
- [GitHub releases](https://github.com/1Password/onepassword-sdk-python/releases) has the new `v<version>` release on the merged commit.

### How publishing is set up

- **PyPI:** the `onepassword-sdk` project has a trusted publisher (Manage → Publishing) for owner `1Password`, repository `onepassword-sdk-python`, workflow `publish-pypi.yml` and environment `pypi`. Renaming the workflow file or the environment breaks publishing until the trusted publisher is updated to match.
- **GitHub:** the `pypi` environment allows deployments from `main`, `beta` and `release/*` only, requires a review from `1Password/open-source`, and has "Prevent self-review" on. It has no secrets.

## Fallback: Publish from Your Machine

Use this only if the workflow can't be used. It needs the PyPI publishing token and will be removed once publishing through GitHub Actions has been proven.

Step 1. To build the wheels and source distribution for PyPI, run in the root of the repo:
```
make build-wheels
```

Step 2. Ensure your GITHUB_TOKEN environment variable is set as this will allow you to create the tags/release and push it.

Step 3. Ensure you have the PyPI credentials to log in when uploading the source and wheels to PyPI.

Step 4. If everything looks good, at the root of the repo, run:
```
make release
```
Congratulations, you have released the newest Python SDK!
