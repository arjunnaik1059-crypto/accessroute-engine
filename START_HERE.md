# Start here

## Run on Mac

1. Unzip the archive. Open Terminal in the extracted `accessroute` directory.
2. Run `python3 --version` (3.10 or newer required).
3. Run `python3 -m unittest discover -s tests -v`.
4. Run `python3 -m accessroute serve` and open `http://127.0.0.1:8765` in Safari or another browser. Stop with Ctrl+C.

## Publish on GitHub

Create a new public repository named `accessroute` (or another available name). Do not initialize it with a README, license or gitignore because these are already included. In Terminal, inside the extracted directory:

```sh
git init
git add .
git commit -m "Initial AccessRoute prototype"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/accessroute.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your real GitHub username. These commands create a new repository locally, stage and commit the files and upload them to the new public repository. Review all files first. No API keys are required. Do not run these commands in an unrelated repository. If GitHub asks you to authenticate, use its normal credential flow; do not paste a token into source files.

Enable private vulnerability reporting in GitHub settings. Open the Actions tab and inspect CI. Review the code and run the manual browser checklist in `docs/VERIFICATION.md`. Use real feedback and sustained maintenance to develop the project. For any application or interview, describe your contributions accurately, including the AI-assisted initial code and the work you personally completed.
