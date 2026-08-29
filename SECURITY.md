# Security

WordNetX is designed for local use.

- The default server binds to `127.0.0.1`.
- User imports are stored in a separate SQLite database.
- Uploaded content is not executed.
- Canonical WordNet data is queried through Wn and is not a user-editable
  workspace.
- Do not expose the development server directly to the public internet.

Report security issues privately to the project maintainer rather than
publishing exploit details in an issue.
