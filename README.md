# SurvivorEdge

SurvivorEdge predicts what share of an NFL survivor pool will pick each team in a given week, and uses those predictions to recommend picks. It is a course project on building a data science pipeline with the help of LLMs, and on validating what the LLMs suggest.

The prediction model is a regression task scored by RMSE in percentage points, with MAE as a secondary metric.

| Folder | Contents |
| --- | --- |
| [`codex_model/`](codex_model/) | The pipeline built with OpenAI Codex: data, scripts, saved models, demo notebook, and docs. See its [README](codex_model/README.md). |

Each LLM's version lives in its own folder, trained and tested on the same data splits so their results can be compared.
