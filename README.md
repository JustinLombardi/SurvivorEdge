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

- **OpenAI Codex**: data discovery, integration, cleaning, modeling, evaluation, the simulator, and the demo. Its prompts are in [the combined prompt and response file](prompts/codex%20prompt%20response.txt) and its pipeline is in [codex_model/](codex_model/).

Each LLM's pipeline lives in its own folder and is trained and tested on the same data splits so their results can be compared.

## Colab notebook

- [Codex submission notebook](notebooks/SurvivorEdge_Codex.ipynb) runs the agreed pipeline stage by stage and verifies the cumulative RMSE scores. Shared Colab project: https://colab.research.google.com/drive/1YyEMe_J1rtfkA8xa5Rh9ZY33wgKdLvUs?usp=sharing
- [SurvivorEdge demo](notebooks/SurvivorEdge_Demo.ipynb) shows the model experiments and recommendation simulator.

## Repository structure

| Path | Contents |
| --- | --- |
| [`data/`](data/) | See [data/README.md](data/README.md) for the files before and after each processing step. Raw nflverse and Yahoo extracts, processed training, tuning and test splits, weekly audits, and the SQLite database. Shared by every LLM's pipeline. |
| [`prompts/`](prompts/) | One text file with the Codex and ChatGPT exchanges and a Codex index by stage. |
| [`notebooks/`](notebooks/) | Copy of the final Colab notebook. |
| [`results/`](results/) | Model comparison tables and saved results, one folder per LLM. See [results/README.md](results/README.md) for the baseline, the final model and the improvement table in one place. The full Codex comparison is in [results/codex/model-comparison.md](results/codex/model-comparison.md). |
| [`codex_model/`](codex_model/) | The Codex pipeline's code: scripts, SQL schema, and docs. See its [README](codex_model/README.md). |
| `slides.pdf` | TODO: add the presentation slides. |
