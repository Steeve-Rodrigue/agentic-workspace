<!-- .claude/commands/audit.md -->
Review the dependency list in package.json.

For each dependency:
1. Check if there are known vulnerabilities
2. Check if a newer major version exists
3. Flag any that are unmaintained (no updates in 12+ months)


Output a markdown table with columns:
| Package | Current | Latest | Vulnerabilities | Status |
