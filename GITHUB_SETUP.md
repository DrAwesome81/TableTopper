# GitHub Setup Guide for TableTopper

## Step 1: Initialize Git Repository

Open a terminal in the project directory and run:

```bash
git init
```

## Step 2: Add Files to Git

```bash
git add .
```

This will add all files except those listed in `.gitignore`.

## Step 3: Make Initial Commit

```bash
git commit -m "Initial commit: TableTopper board game manager"
```

## Step 4: Create GitHub Repository

1. Go to [GitHub.com](https://github.com) and sign in
2. Click the "+" icon in the top right, then "New repository"
3. Name it (e.g., "TableTopper")
4. **Do NOT** initialize with README, .gitignore, or license (we already have these)
5. Click "Create repository"

## Step 5: Connect Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these (replace `YOUR_USERNAME` and `YOUR_REPO_NAME`):

```bash
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git branch -M main
git push -u origin main
```

## Important Notes

### Database Files
The `.gitignore` currently **includes** database files (`.db`). If you want to exclude them from GitHub (recommended if they contain user data), uncomment these lines in `.gitignore`:
```
# *.db
# *.sqlite
# *.sqlite3
```

### Assets Folder
The `.gitignore` currently **includes** the `assets/` folder. If your assets are large or you want to exclude them, uncomment this line:
```
# assets/
```

### Environment Variables
The `.env` file is excluded by default. Make sure any API keys or secrets are in `.env` and not committed to the repository.

## Future Updates

To push changes:
```bash
git add .
git commit -m "Description of changes"
git push
```

