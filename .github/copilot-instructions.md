# GitHub Copilot Instructions

The full instructions for AI agents are in [AGENTS.md](../AGENTS.md). This is a short summary for Copilot features that do not read that file. If the two differ, follow `AGENTS.md`.

- This repository holds community standards: Markdown documents and GitHub templates that other projects copy. There is no application code. Treat every sentence with the same care as code.
- Write in clear, simple English, and use the imperative mood for instructions.
- Use one `#` title per file, Title Case headings, `-` for bullet lists, and relative links. Do not hard-wrap paragraphs, and keep tables aligned.
- In `.github/PULL_REQUEST_TEMPLATE.md`, start links with `../blob/HEAD/`.
- When you add, remove, or rename a file, update the file lists in `README.md`, `CONTRIBUTING.md`, and `AGENTS.md`.
- When you change a convention, update every file that describes it.
- Use the commit format `<type>(<scope>): <message> (refs #<issue>)`, and disclose AI involvement as described in `AI_POLICY.md`.
- Before you commit, run `npx --yes markdownlint-cli2 "**/*.md"` and `python3 scripts/check_docs.py`.
- Do not change the text of `LICENSE`, the attribution in `CODE_OF_CONDUCT.md`, or existing changelog entries.
- Never add secrets, personal data, or hidden characters. Never approve or merge pull requests, create tags, or publish releases.
