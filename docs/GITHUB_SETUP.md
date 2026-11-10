# GitHub setup and team workflow

Status: published at https://github.com/arelardya/cloud-computing-midterm as a private repository on branch `main`. All three collaborators have been invited. Frontend/backend/Docker integration is complete in the integration changes; see README.md for current status.

## Publish

Repository name: `cloud-computing-midterm`. Give the lecturer access or change visibility if the class requires it. The repository is already created; the commands below are reference instructions for recreating a separate copy and should not be run again for this repo.

After logging into your intended GitHub account, run from this folder:

```sh
gh auth login --hostname github.com
gh auth status
git status
```

If the folder has not been initialized yet:

```sh
git init -b main
git add .
git commit -m "Add midterm team plan and integration contract"
```

If it is already initialized, keep its existing history. Check `git remote -v` before creating a new remote. With no existing remote:

```sh
gh repo create cloud-computing-midterm --private --source=. --remote=origin --push
```

Use a different name if it already exists. Verify the repo contents and visibility before sharing its link. Never paste a personal access token into a commit or group chat.

## Collaborate

1. Add the other three GitHub users in the repo's Settings → Collaborators, and have them accept.
2. Add names/NIMs and agreed roles to README.md.
3. Create the four role issues and one integration/demo issue from TEAM_PLAN.md.
4. Work on branches such as `feat/backend`, `feat/frontend`, `infra/docker`, and `ci/jenkins`.
5. Open small pull requests. One teammate reviews before merge; the author explains how they checked their work.
6. Pull latest `main` before starting each session. Merge ready pieces early so integration is not left until the last day.

Jenkins should deploy the `main` branch. The Jenkins owner configures the job's SCM branch accordingly and verifies a feature-branch push does not deploy. The final demonstration must show an actual main-branch push/merge causing the webhook-triggered pipeline.

## Jenkins handoff

Current setup instructions are in [JENKINS_SETUP.md](JENKINS_SETUP.md).

The PDF requires a PAT and specifies classic-token `repo` and `admin:repo_hook` scopes. The account owner creates it and stores it in Jenkins Credentials as the assignment describes. The Jenkins owner records the credential ID in setup instructions, never the token value. Configure a reachable `/github-webhook/` endpoint, validate delivery, and keep webhook secrets in credential/configuration storage. A local-only Jenkins URL is not reachable from GitHub without an appropriate reachable host or tunnel.

The final README must describe the actual host, tools/plugins, credential ID, job type, main-branch selection, webhook configuration, deployment path, and all five stage checks. Do not claim success until a real push has produced a successful deployment.
