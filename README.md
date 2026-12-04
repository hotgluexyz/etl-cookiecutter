# hotglue ETL Cookiecutter

## Run (recommended)

Uses the **newest** `cookiecutter` on your machine (fixes `~/.local/bin` 2.1.x vs pyenv 2.6):

```bash
/path/to/etl-cookiecutter/cookiecutter-etl
```

Flow: **Basic** or **Transformation** → **One-way** or **Bidirectional** → only the prompts that apply.

## Plain `cookiecutter` can fail in another terminal

If `which -a cookiecutter` shows **two** paths, the first one may be **2.1.x** (no nested templates). Symptoms: `repo_name` error, or WRITE prompts on a one-way flow, or no **Transformation flow** step.

```bash
which -a cookiecutter
cookiecutter --version   # want ≥ 2.3
```

Fix PATH or use **`cookiecutter-etl`** / **`./scaffold`** above.

If prompts look wrong after template changes, clear replay:

```bash
rm -f ~/.cookiecutter_replay/etl-cookiecutter.json
```

## Direct variants (any Cookiecutter 2.x)

```bash
cookiecutter .../basic
cookiecutter .../transformation/one-way
cookiecutter .../transformation/bidirectional
```