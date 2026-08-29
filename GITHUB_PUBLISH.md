# GitHub publish checklist

Before the first push:

```powershell
python -m pytest
git status
```

Confirm these are not tracked:

```text
.venv/
wordnetx_data/
*.sqlite3
.env
```

Then:

```powershell
git init
git add .
git commit -m "Build WordNetX local semantic explorer"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/WordNetX.git
git push -u origin main
```
