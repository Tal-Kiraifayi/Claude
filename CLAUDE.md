# Repository instructions

This repository holds the standards themselves. Changing it changes how every session works, so:

- Follow the standards in this repository when editing it: comply or explain, established terms, ADRs for decisions.
- Keep each file single-purpose. The SOP is loaded into every session, so keep it lean; depth goes in the on-demand files it points to.
- Keep the owner's words in `insights/owner-commentary.md` exactly as given.
- Paraphrase books and paid standards. Do not reproduce their text.
- This repository is public. No personal data, private paths, client names or employer details in any file, commit, issue or pull request.
- When a cited source changes, update `education/reading-index.html` in the same change.
- The `team-method` plugin carries generated copies of three standards. After editing one, run `scripts/sync-team-method.sh`; run `claude plugin validate .` after editing a manifest, card or skill, and bump the plugin version when a change should reach installed copies.
