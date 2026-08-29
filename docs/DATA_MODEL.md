# Data model

## Canonical lexical data

Owned by Wn:

- words
- forms
- senses
- synsets
- definitions
- examples
- relations
- lexicon metadata

WordNetX does not create a second canonical database.

## Workspace

SQLite tables:

### notes

- id
- title
- body
- created_at
- updated_at

### imports

- id
- filename
- media_type
- size_bytes
- content
- created_at

Imported files are stored as text only. They are never executed.
