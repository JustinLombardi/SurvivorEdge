# SurvivorEdge

SurvivorEdge predicts what share of an NFL survivor pool will pick each team in a given week, and uses those predictions to recommend picks. It is a course project on building a data science pipeline with the help of LLMs, and on validating what the LLMs suggest.

## Team members

- Antonino Guarraci
- Benedetto Guidi
- Justin Lombardi
- Richard Mauricio
- Vladimir Todorov
- Jimmy Ye

## Topic

Predicting how a survivor pool's entries split across NFL teams each week (COMP 333). The model uses closing-odds win probabilities and Yahoo's reported pick shares, and a Monte Carlo simulator turns those predictions into weekly pick recommendations. Pick-share prediction is a regression task, and every model comparison uses RMSE in percentage points.

## LLMs used

- **OpenAI Codex**: data discovery, integration, cleaning, modeling, evaluation, the simulator, and the demo. Its prompts are in [prompts/codex/](prompts/codex/) and its pipeline is in [codex_model/](codex_model/).

Each LLM's pipeline lives in its own folder and is trained and tested on the same data splits so their results can be compared.

## Colab notebook

- TODO: add the Colab link. A copy of the final notebook is in [notebooks/SurvivorEdge_Demo.ipynb](notebooks/SurvivorEdge_Demo.ipynb).

## Repository structure

| Path | Contents |
| --- | --- |
| [`data/`](data/) | See [data/README.md](data/README.md) for the files before and after each processing step. Raw nflverse and Yahoo extracts, processed training, tuning and test splits, weekly audits, and the SQLite database. Shared by every LLM's pipeline. |
| [`prompts/`](prompts/) | Prompts and LLM responses, organized by LLM and by project stage. |
| [`notebooks/`](notebooks/) | Copy of the final Colab notebook. |
| [`results/`](results/) | Model comparison tables and saved results, one folder per LLM. See [results/README.md](results/README.md) for the baseline, the final model and the improvement table in one place. The full Codex comparison is in [results/codex/model-comparison.md](results/codex/model-comparison.md). |
| [`codex_model/`](codex_model/) | The Codex pipeline's code: scripts, SQL schema, and docs. See its [README](codex_model/README.md). |
| `slides.pdf` | TODO: add the presentation slides. |
