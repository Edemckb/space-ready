# Contributing

Contributions are welcome for new SDK checks, clearer messages, and small reproducible fixtures.

1. Add a failing test or example for the deployment problem.
2. Keep checks offline and deterministic.
3. Run `python -m unittest discover -s tests -v`.
4. Run `space-ready --strict examples/gradio-space`.

Security checks should report file paths only and must never print secret contents.

