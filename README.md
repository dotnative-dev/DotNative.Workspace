# DotNative Workspace

One checkout pins three independent repositories. Each workspace commit records the exact source revisions in Git. Updating a component's default branch leaves the workspace unchanged.

| Submodule | Responsibility |
| --- | --- |
| [DotNative](https://github.com/dotnative-dev/DotNative) | C# framework, Rust runtime, platform renderers, CLI and templates |
| [DotNative.Plugins](https://github.com/dotnative-dev/DotNative.Plugins) | Plugin SDK, adapters, templates and independently versioned plugins |
| [DotNative.Studio](https://github.com/dotnative-dev/DotNative.Studio) | Desktop editor, inspector and editor tests |

## Get started

```sh
git clone --recurse-submodules https://github.com/dotnative-dev/DotNative.Workspace.git
cd DotNative.Workspace
python3 scripts/verify.py
```

For an existing workspace with clean submodules, run `git submodule sync --recursive` and `git submodule update --init --recursive`. The verification script uses Git and Python 3. Use `python3 scripts/verify.py --remote` to check that GitHub serves each committed revision without changing local files.

## Run Studio tests

Use .NET SDK 10.0.405 or a compatible .NET 10 feature band. Run from the Studio directory so the SDK finds its global.json.

```sh
cd DotNative.Studio
dotnet run --project tests/DotNative.Studio.Tests -c Release
```

Studio restores the published framework and FilePicker rc.7 packages. Editing sibling sources does not automatically replace those packages. The framework still contains its original Studio sources and native packaging workflow during the transition. The [plugin catalog](https://github.com/dotnative-dev/DotNative.Plugins/blob/58bfd7e2caa503eda36d501cdbeb799c266073d3/docs/plugins.md) describes package selection and independent builds. The Plugins pin includes the imported plugin histories. These pins establish a reproducible development baseline. Full cross-platform release qualification is pending.

## Update a component

Start a branch in the component before editing a detached checkout. Commit, test and push component changes first. Once that revision is available upstream, stage only the intended submodule path in this repository. Review `git diff --cached --submodule=log`, commit the pointer update and run both verification modes. Include test evidence in the workspace change.
