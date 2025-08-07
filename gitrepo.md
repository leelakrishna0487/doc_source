# Cleaning Git History and Removing Large Files

If you accidentally committed large files or files that should be ignored (e.g., those listed in `.gitignore`), follow these steps to clean your git history and safely push to GitHub:

## 1. Install `git-filter-repo`

On macOS (with Homebrew):
```sh
brew install git-filter-repo
```

## 2. Remove All Files Listed in `.gitignore` from Git History

```sh
git filter-repo --invert-paths --paths-from-file .gitignore --force
```

- This command rewrites your history, removing all files listed in `.gitignore` from every commit.
- Note: This will remove your `origin` remote (for safety). You'll need to re-add it.

## 3. Re-add Your GitHub Remote

```sh
git remote add origin https://github.com/<your-username>/<your-repo>.git
```
Replace the URL above with your repository's remote URL.

## 4. Force Push the Cleaned Repository

```sh
git push --force origin main
```

- This will overwrite the remote history with your cleaned history.
- If you see warnings about large files (over 50MB), consider using [Git Large File Storage (LFS)](https://git-lfs.github.com/) for those files in the future.

## 5. Prevent Future Issues
- Make sure your `.gitignore` is up-to-date before committing.
- Never commit large files or secrets.
- Use Git LFS for files larger than 50MB.

---

**For more info:**
- [git-filter-repo docs](https://github.com/newren/git-filter-repo)
- [GitHub's guide on removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
