# Notes for AI coding agents

This project follows NumPy's AI policy:
https://numpy.org/devdocs/dev/ai_policy.html

In practice:

- Do not open pull requests, file issues, or post comments on your own. A human
  must review all generated code and submit it themselves.
- Do not write issue text, PR descriptions, or review replies for the human to
  post. They must write those themselves (AI help with translation or grammar is
  fine).
- Remind the human that the PR must disclose AI use: which tools, how they were
  used, and which code or text they generated.
- Keep changes small and focused, and make sure the human understands them.

## Comments and tests

Write for a reviewer or future maintainer who never saw your conversation with
the human:

- Use plain technical English. Explain what the code does and why, without
  relying on anything discussed in the conversation.
- Describe the code as it is, not how it changed while you worked on it. Avoid
  phrases like "now warns" or "no longer does Y"; history belongs in the commit
  message and PR description.
- Give every new test a docstring that states what it checks and why: name the
  exact warning, error or behavior it guards against.
- Explain parts that a reader could reasonably ask about, such as each part of
  a regular expression or a number that looks arbitrary.
- Give a reason after every `# noqa`.

## Development

- Install: `pip install -e . --group test` (or `--group dev` for docs and
  pre-commit too)
- Run tests: `pytest numpydoc`
- Lint/format: `pre-commit run --all-files`
