# Git Version Control

Git is a distributed version control system. It records every change made to the files of a project so that you can see the history, compare versions, go back to an earlier state and work with other people without overwriting their work.

## Core concepts
A repository (repo) stores the project and its full history. A commit is a saved snapshot with a message. A branch is an independent line of development, and merging combines a branch back into another one. A remote such as GitHub is a hosted copy of the repository that you push to and pull from.

## Common commands
git init creates a repository, git add stages changes, git commit -m "message" saves them, git status shows what changed, git log shows the history, git branch and git switch manage branches, git merge combines branches, git push uploads commits and git pull downloads them. To undo the last commit but keep your changes staged, run git reset --soft HEAD~1.

## Why data scientists use Git
Git tracks code and notebooks, supports teamwork through branches and pull requests, and makes experiments reproducible. Large data files do not belong in Git; tools such as DVC or Git LFS version big datasets and models next to the code.
