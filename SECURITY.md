# Security policy

## Supported versions

Only the latest release receives fixes.

## Reporting a vulnerability

Use **Report a vulnerability** on the Security tab of this repository. Please do not open a public issue. This is a
small project: expect a first answer within about a week.

## Grading files you do not trust

A STEP file is data, but it is parsed by a large native library (Open CASCADE Technology). The grader reduces the risk
by reading each file in a separate process with a time limit and a 100 MB size limit. That contains crashes and hangs.
**It is not a security sandbox**: the process has the same permissions as you do, and its memory use is not limited. If you
accept files from strangers, run the grader in a container or virtual machine without network access or credentials.

`deta-bench interop` reads the file in the main process, and should only be used on files you trust.

Python files that lie next to a submission are not imported or executed when you use the `deta-bench` command.

The package makes no network connections and collects no data. Case files are JSON and are never executed.
Files in `reference_models/` and any submission scripts are ordinary Python code: read them before you run them.
