# DubiumRx

Quarto website for https://dubiumrx.ca. This is an explicitly satirical project.

## Local development

```sh
quarto preview
quarto render
```

Source content is stored as `.qmd` files. Add approved public content only.
The rendered static website is in `_site/` and is intentionally ignored by Git.
The GitHub Actions workflow builds and deploys it from the `main` branch.

## First publication

From this directory, in a terminal with network access:

```sh
gh auth status
gh repo create bob-debilder/dubiumrx --public --source=. --remote=origin --push
```

If the repository already exists, inspect it first rather than overwrite it.
On GitHub, visit Settings → Pages and select **GitHub Actions** as the publishing
source. Then run the Publish Quarto website workflow from the Actions tab.

## Custom domain

Verify the domain in your GitHub account's Pages settings. Configure the
custom domain `dubiumrx.ca` in this repository's Pages settings before pointing
DNS records at GitHub Pages. GitHub Actions deployments use the Pages setting,
not the CNAME file, to activate the domain. The source CNAME is retained as
documentation and for compatibility with branch-based publication.

Follow the current official instructions:
- https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site
- https://quarto.org/docs/publishing/github-pages.html

Once the DNS check succeeds, enable HTTPS enforcement. Do not modify mail
records. Do not publish drafts, private source material, or sensitive data.

## Computational papers

The starter build renders static Quarto Markdown. Before adding executable
R or Python analysis, configure its runtime and dependencies in the workflow,
or use appropriately verified frozen results.

## Visitor counter

The public footer displays the cumulative GoatCounter page-visit total for
dubiumrx.ca. The dashboard at https://dubiumrx.goatcounter.com/ is restricted
to logged-in account users. Visits are counted only on the live domain; local
previews and archived copies do not contribute. The total is not a count of
distinct people and can omit visits blocked by browsers or ad blockers.


## Published update timestamp

GitHub Actions stamps the rendered homepage immediately before uploading the
GitHub Pages artifact. It compares the fingerprint of public source files and
resources against the last deployed homepage. Changed source receives the
current UTC timestamp; rebuilding identical inputs preserves the earlier
timestamp. The initial installation stamps the first publication. If the
prior homepage cannot be retrieved, the build stops rather than silently
publishing an inaccurate timestamp. The source index carries a preview
placeholder; no timestamp is committed.
