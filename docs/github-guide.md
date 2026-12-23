# GitHub Guide: How We Work on Bantay Dalan

> **How to use this file:** read it once from top to bottom. Keep it open for your first few tasks. You can also give it to your AI assistant and ask: *"I'm new to Git. Walk me through step N of this guide."*

This guide is for everyone on the team, especially if this is your first team project on GitHub.

---

## 1. The 8 words you need to know

| Word | What it means, in simple words |
| --- | --- |
| **Repository (repo)** | The project folder that lives on GitHub. Ours is `bantay-dalan/cdo-ai-accident-tracker`. |
| **Clone** | Download the repo to your computer, one time only. |
| **Commit** | Save a snapshot of your changes, with a short message. Like a save point in a game. |
| **Branch** | Your own copy of the code where you work on one task. It doesn't affect anyone else. |
| **`main`** | The main branch. It always has the working version. **Nobody edits it directly.** |
| **Push** | Upload your commits from your computer to GitHub. |
| **Pull** | Download the newest changes from GitHub to your computer. |
| **Pull Request (PR)** | A request that says: "Please review my branch and add it to `main`." |

---

## 2. Our rules (read these first)

1. **Never work on `main`.** Always make a new branch for each task.
2. **One task = one Issue = one branch = one PR.** Don't mix two tasks in one PR.
3. **Only touch your own folder.** Frontend → `frontend/`, Backend → `backend/`, AI → `ai-service/`. If you need a change in someone else's folder, tell them.
4. **Pull `main` before you start a new task**, so you begin from the newest code.
5. **Every PR needs 1 approval** from a teammate. Then it merges automatically.
6. **Never commit secrets.** API keys and passwords go in `.env`, and `.env` is already ignored by Git. Only commit `.env.example` with empty values.
7. **Never commit `node_modules/`, `venv/` or build folders.** The `.gitignore` already blocks them, so don't force-add them.
8. **Don't change the API contract (`docs/api.md`) alone.** Talk to the team first.
9. **Small commits, clear messages.** For example `Add severity colors to map pins`, not `update` or `asdf`.
10. **Stuck for more than 30 minutes? Ask** in the group chat. Post a screenshot of the error.

---

## 3. One-time setup (do this once)

1. **Accept the invite** to the `bantay-dalan` organization (check your email or https://github.com/notifications).
2. **Install Git:** https://git-scm.com/downloads. During setup, the default options are fine.
3. **Tell Git who you are.** Open a terminal (in VS Code: **Terminal → New Terminal**) and run:
   ```bash
   git config --global user.name "Your Name"
   git config --global user.email "the-email-you-use-on-github@example.com"
   ```
4. **Clone the repo** into a folder you like, for example `Documents`:
   ```bash
   cd Documents
   git clone https://github.com/bantay-dalan/cdo-ai-accident-tracker.git
   cd cdo-ai-accident-tracker
   ```
   The first time you push, a browser window opens so you can sign in to GitHub. Sign in and allow it.
5. **Open the folder in VS Code:** `code .` (or **File → Open Folder**).

> **Prefer buttons over commands?** VS Code's **Source Control** tab (the branch icon on the left) can do everything below with buttons. **GitHub Desktop** (https://desktop.github.com) is another easy option. The steps are the same; only the buttons differ.

---

## 4. The everyday loop (do this for every task)

### Step 1: Pick your task
Go to the **Issues** tab or the [task board](https://github.com/orgs/bantay-dalan/projects). Pick the **lowest-numbered open issue assigned to you**. On the board, move it to **In progress**.

### Step 2: Get the newest `main`
```bash
git checkout main
git pull
```

### Step 3: Make a branch for the task
Branch names: `feature/...` for new things, `fix/...` for bug fixes, `ai/...` for AI work. Put the issue number in it.
```bash
git checkout -b feature/3-map-page
```

### Step 4: Code, test, commit (repeat)
Work in small pieces. Each time one small piece works:
```bash
git status                 # see what changed
git add .                  # stage all changes
git commit -m "Add map with CDO center and OSM tiles"
```
**Check `git status` before `git add .`** If you see `.env`, `node_modules` or other files that shouldn't be there, stop and ask.

### Step 5: Push your branch
The first push of a new branch:
```bash
git push -u origin feature/3-map-page
```
Later pushes on the same branch: just `git push`.

### Step 6: Open a Pull Request
1. On GitHub, a yellow bar appears: **"feature/3-map-page had recent pushes" → Compare & pull request**. Click it.
2. **Title:** what you did, for example `Map page with pins and severity colors`.
3. **Description:** fill in the template. Write **`Fixes #3`** (your issue number). This closes the issue automatically when the PR merges.
4. Add a **screenshot** if you changed something visible.
5. Click **Create pull request**.
6. Click **Enable auto-merge → Confirm auto-merge**.
7. Tell the team in the group chat: *"PR #__ is ready for review."*

### Step 7: Review and merge
- A teammate reviews it. If they ask for changes, fix them **on the same branch**, then commit and `git push` again. The PR updates by itself.
- Once a teammate **approves**, the PR **merges automatically**.
- Then click **Delete branch** on the PR page, and on your computer:
  ```bash
  git checkout main
  git pull
  ```
- Start again from Step 1 with your next task.

---

## 5. How to review a teammate's PR

Everyone reviews. It's also how you learn the other parts of the project.

1. Open the PR → **Files changed** tab.
2. Read the changes. Ask questions with the **+** button next to a line.
3. Check these:
   - Does it match the issue?
   - Does it follow `docs/api.md` (field names, routes)?
   - Are there no secrets, keys or passwords in the code?
   - Did it only change files in that person's folder?
4. Top right: **Review changes** →
   - **Approve** if it's good. The PR then merges automatically.
   - **Request changes** if something must be fixed. Say exactly what and why.
   - **Comment** if you only have questions.

Be kind and specific: *"Can we rename `sev` to `severity` so it matches the contract?"* is better than *"wrong"*.

Try to review within **24 hours**, so nobody stays blocked.

---

## 6. Common problems and fixes

| Problem | What to do |
| --- | --- |
| I made changes on `main` by mistake (not committed yet) | `git checkout -b feature/your-task`. Your changes move to the new branch. |
| I committed on `main` by mistake | Don't push. Run `git branch feature/your-task`, then `git reset --hard origin/main`, then `git checkout feature/your-task`. Ask if unsure. |
| `git push` was rejected on `main` | Good, that's our rule working. Make a branch and push that instead. |
| My PR says **"This branch is out-of-date"** | Click **Update branch** on the PR page. |
| My PR has a **merge conflict** | Two people changed the same lines. Click **Resolve conflicts** on GitHub, keep the right lines, delete the `<<<<<<<`, `=======`, `>>>>>>>` markers, then **Mark as resolved → Commit merge**. Ask the other person if you're not sure which lines are right. |
| `git pull` shows a conflict on my computer | Open the files VS Code marks in red, pick **Accept Current / Incoming / Both**, save, then `git add .` and `git commit`. |
| I committed a secret (API key, password) | Tell the team **right away**. Change (rotate) the key on the service's website. Deleting it from the code isn't enough, because it stays in the Git history. |
| I don't know what state I'm in | Run `git status`. It tells you your branch and what changed. Paste its output to your AI assistant or the group chat. |

---

## 7. Commit message examples

Good:
- `Add accident list with today/week/all filter`
- `Fix crash when lat is null`
- `Add 20 test reports for eval`

Bad:
- `update`
- `changes`
- `final final na jud`

---

## 8. Quick command cheat sheet

```bash
git status                        # where am I, what changed?
git checkout main                 # go to main
git pull                          # get the newest code
git checkout -b feature/N-name    # new branch for issue N
git add .                         # stage changes
git commit -m "Clear message"     # save a snapshot
git push -u origin feature/N-name # first push of the branch
git push                          # later pushes
git log --oneline -5              # last 5 commits
```
