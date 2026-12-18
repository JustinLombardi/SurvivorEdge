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

-  **Anthropic Claude** (Claude Opus 5.5 in Claude Code): data discovery, integration, cleaning, transformation, feature selection, modeling, testing, the pick recommendation tool, and an independent verification script. Its prompts are in [the Claude prompt and response file](prompts/claude%20prompt%20response.txt), its pipeline is in [claude_model/](claude_model/), and its results are in [results/claude/](results/claude/). The [Claude Colab notebook](https://colab.research.google.com/github/R-Mauricio13/SurvivorEdge-DirectLLM/blob/main/notebooks/survivoredge_pipeline.ipynb) scores each stage on 2026 Weeks 1–9 (272 team-week rows). Its final model, a linear softmax share model, has an RMSE of 3.2141 pp on those rows, against 6.5169 pp for its raw baseline. The 2026 predictions were frozen before the 2026 pick shares were released. It uses the same four raw data files as the Codex pipeline.

Each LLM's pipeline lives in its own folder and is trained and tested on the same data splits so their results can be compared.

## Colab notebook

- [Codex submission notebook](notebooks/SurvivorEdge_Codex.ipynb) runs the agreed pipeline stage by stage and verifies the cumulative RMSE scores. Shared Colab project: [https://colab.research.google.com/drive/1YyEMe_J1rtfkA8xa5Rh9ZY33wgKdLvUs?usp=sharing](https://colab.research.google.com/drive/1_PBrAHVlbk6Ye7bP7dnbgopYZo-idL8K)
- [SurvivorEdge demo](notebooks/SurvivorEdge_Demo.ipynb) shows the model experiments and recommendation simulator.

## Repository structure

| Path | Contents |
| --- | --- |
| [`data/`](data/) | See [data/README.md](data/README.md) for the files before and after each processing step. Raw nflverse and Yahoo extracts, processed training, tuning and test splits, weekly audits, and the SQLite database. Shared by every LLM's pipeline. |
| [`prompts/`](prompts/) | One text file with the Codex and ChatGPT exchanges and a Codex index by stage. |
| [`notebooks/`](notebooks/) | Copy of the final Colab notebook. |
| [`results/`](results/) | Model comparison tables and saved results, one folder per LLM. See [results/README.md](results/README.md) for the baseline, the final model and the improvement table in one place. The full Codex comparison is in [results/codex/model-comparison.md](results/codex/model-comparison.md). |
| [`codex_model/`](codex_model/) | The Codex pipeline's code: scripts, SQL schema, and docs. See its [README](codex_model/README.md). |
| `slides.pdf` | The slides for the presentation |
