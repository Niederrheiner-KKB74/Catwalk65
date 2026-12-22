# Stable releases

A statement from the owner such as “Stage 2b ist bestätigt” in the context
of the pending hardware test is the approval. GitHub does not read the chat.
The maintainer or coding agent records the decision in the repository.

1. Identify the exact main-branch commit tested on hardware. Check that the
   PRG and D81 match the SHA256SUMS in its release directory. If the tested
   version is unclear, resolve it with the owner before recording anything.
2. In the status update on main, add one file named `.github/stable/stage2b`
   for Stage 2b, for example. It contains only the full 40-character lowercase
   Git commit SHA of the tested build and a newline. Stage IDs use “stage”
   followed by a digit and optionally more lowercase letters and digits.
   Leave previous approvals and released files untouched.
3. Check [Stable tags](https://github.com/Niederrheiner-KKB74/Catwalk65/actions/workflows/stable-tags.yml)
   and verify the target with `git ls-remote --tags origin refs/tags/stage2b-stable`.
   Confirm publication only after the remote points to the expected SHA.

The workflow reconciles every committed approval on a matching push to main.
It also runs after edits to the workflow or its checker. **Run workflow** on
main retries the recorded approvals without accepting a tag or SHA as input.
A failed job can also be rerun. No personal token is needed. The job uses
the repository's temporary GitHub token with contents write permission.

All targets must be ancestors of the checked-out commit. All release binaries and
their checksum manifest must still match the approved tree. The check uses
Git blobs to avoid platform-specific line endings. Existing lightweight or
annotated tags for the same commit are accepted. A conflict or failed check
blocks the whole push. Missing tags are pushed atomically without force.
Deleting a tag alone will cause its recreation at the next reconciliation.

For a read-only check, use `python3 -I tools/stable_tags.py` from the root of
a full clone. It checks committed records at HEAD against origin. Only the
Actions job should run it with `--publish`. The two initial records preserve
the existing Stage 1b and Stage 2a tags, which point at their respective
approval commits. Further approvals point directly at the tested commit.
