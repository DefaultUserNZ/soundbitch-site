# soundbitch.nz

The SoundBitch website, served by Cloudflare Pages (project `soundbitch`).

## Changing the site

1. Branch from `main`, edit the files (`index.html`, `karaoke/index.html`, `img/`, `_headers`) and check them in a browser.
2. Run the site check: `python3 .github/scripts/check-site.py`. It finds broken links, and anything that shouldn't be published.
3. Push the branch and open a pull request. The **Site check** must pass before `main` accepts it.
4. Merge. The **Deploy** workflow publishes `main` to soundbitch.nz, then checks the site is serving that commit. Cloudflare's deployment list shows the commit each deployment came from.

To redeploy without a change: Actions › Deploy › Run workflow, on `main`.

To undo a bad change: revert its pull request, which deploys the previous version. Or, in Cloudflare Pages › Deployments, roll back to an earlier deployment.

Everything except dot-files and this README is published.
