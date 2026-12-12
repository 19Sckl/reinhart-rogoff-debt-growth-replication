# Publish this project to GitHub — step by step

This guide assumes the GitHub-ready folder is `reinhart-rogoff-debt-growth-replication` and that you will decide whether it should be public or private. The checked-in files already include the historical and WDI data snapshots, source archive, outputs, README, requirements, tests, and a GitHub Actions workflow.

## Before publishing

1. **Choose visibility.** Public is appropriate for open replication work only if you are comfortable with the data provenance and reuse terms. If unsure, create a private repository first.
2. **Review `LICENSES.md`.** This is a mixed-provenance project. The upstream PERI page describes the HAP archive's code/data license as BSD 2-Clause; WDI requires World Bank attribution and source-specific terms. Decide what license, if any, you want for your own additions. Do not apply one blanket license to third-party material without checking compatibility.
3. **Keep credentials out.** This project needs no API key. Do not add Google credentials, GitHub tokens, passwords, or `.env` files. `.gitignore` excludes common local environments and secrets.
4. **Review the repository contents.** Check `FILE_INDEX.md`, especially the historical dataset, dated WDI snapshot, HAP archive, and `output/`. The files currently fit ordinary GitHub limits; Git LFS should not be needed.

## Option A — GitHub Desktop (recommended if new to Git)

1. Sign in at [github.com](https://github.com/) and choose **New repository**.
2. Repository name: `reinhart-rogoff-debt-growth-replication`.
3. Add a short description, for example: `Reproducible Reinhart–Rogoff debt-growth replication with HAP audit and WDI extension.`
4. Choose **Public** or **Private**. If you want a smooth first clone, check **Add a README file**. Do not add a GitHub-generated license or `.gitignore`: the project includes `.gitignore` and `LICENSES.md` provenance notes, but deliberately does not assert a blanket license for your own contributions. The project README will replace GitHub's starter README.
5. Create the repository. In GitHub Desktop, choose **File → Clone repository**, select your new repository, and choose a local folder you can find easily.
6. Open the cloned repository's folder in Finder / File Explorer. Copy the **contents** of this GitHub-ready folder into the cloned repository. Include hidden files and folders such as `.gitignore`, `.gitattributes`, and `.github/`. If prompted about `README.md`, replace the starter README with this project's README.
7. Return to GitHub Desktop. Review the changed-file list. Confirm that `README.md`, `requirements.txt`, `code/`, `data/`, `docs/`, `output/`, `source/`, `tests/`, and `.github/workflows/` are present. Do not commit `.venv/`, caches, or secrets.
8. In the summary box, enter `Add reproducible debt-growth replication project`; choose **Commit to main**.
9. Click **Push origin**. Wait for the upload to finish.
10. Open the repository in your browser. Confirm that the README renders, folders are visible, and the PDF opens under `docs/`.

## Option B — Git command line

Install Git, create the GitHub repository as above, then run the commands below. Replace `<YOUR-USERNAME>` with your actual GitHub username. If your account is an organization, use the organization name instead.

```bash
git clone https://github.com/<YOUR-USERNAME>/reinhart-rogoff-debt-growth-replication.git
cd reinhart-rogoff-debt-growth-replication
```

Copy the **contents** of the Drive/local project folder (including hidden files) into this cloned folder. Then:

```bash
git status --short
# Inspect the list. Make sure it contains only intended project files.
git add -A
git status
# Review the staged list one more time.
git commit -m "Add reproducible debt-growth replication project"
git push origin main
```

If Git says the branch is not `main`, run `git branch --show-current`. Push the branch it names, or rename it with `git branch -M main` and then run `git push -u origin main`.

## Verify the project locally before / after the first push

From the repository root, create a Python environment and run the included checks:

```bash
python -m venv .venv
# Activate it (see README.md for Windows PowerShell syntax)
source .venv/bin/activate
python -m pip install -r requirements.txt
python code/replicate_rr.py
python code/modern_wdi_extension.py
python -m unittest discover -s tests -v
```

Expected historical check: 1,275 rows, 20 countries, 1,175 complete debt-growth rows, no duplicate country-years, no source-bucket mismatches, and a pooled `>90%` mean near 2.168%. The WDI extension runs against its **included snapshot** and does not need to call the API unless you pass `--refresh`.

## Make the repository look polished

1. **About panel:** on the repo homepage, click the gear near **About**. Set the description from Step 3. Add topics such as `reproducible-research`, `economics`, `macroeconomics`, `public-debt`, `replication`, and `python`.
2. **README preview:** check the key result, quickstart, repository map, and limitations are visible without opening another file. The README intentionally says this is descriptive, not causal.
3. **Actions tab:** open **Actions**. The workflow at `.github/workflows/reproducibility.yml` reruns both analyses on push and pull requests, then checks the stored results. Wait for a green run; inspect logs if anything fails.
4. **Citations and sources:** make sure `CITATION.md`, `LICENSES.md`, and `source/HAP_readme_2013-05-17.txt` remain in the commit. Preserve upstream notices.
5. **First release (optional):** after the default-branch checks pass, select **Releases → Draft a new release**, create tag `v1.0.0`, and summarize that it packages the RR/HAP historical re-tabulation and dated WDI extension.
6. **Keep it reproducible:** when you change a script or data snapshot, rerun both scripts and tests, update the snapshot metadata/retrieval date, explain the change in the commit message, and review `git diff` before pushing.

## Common GitHub issues

- **README conflict:** if GitHub initialized a README, copying this project's README over it is expected. Commit the replacement.
- **Hidden `.github` folder missing:** some file browsers hide dotfiles. Use GitHub Desktop or a terminal copy command that includes hidden files.
- **Authentication failure:** use GitHub Desktop's sign-in flow or GitHub's official credential manager. Do not paste a personal access token into this README or commit it.
- **Actions failing on a fresh snapshot:** confirm `data/wdi_snapshot_1970_2024.csv` and its metadata file are committed. The default script uses that local snapshot; CI should not need the live API.
- **Public license questions:** the repository intentionally documents mixed provenance rather than making legal claims on the owner's behalf. Resolve the license for your own code before inviting reuse.

## How we can do the final walkthrough together

After you create the repo, send me its URL (or say whether you used GitHub Desktop or the command line). I can then tailor the exact next clicks/commands to your actual repo, help troubleshoot the first push, and review the README / Actions result with you.
