# Prompts and LLM responses

Prompts and LLM guidance are grouped by LLM, one folder per LLM. The summary follows project stages. The full history follows the order of the chat.

| LLM | File | What it holds |
| --- | --- | --- |
| Codex | [codex/SurvivorEdge_AI_Prompts.txt](codex/SurvivorEdge_AI_Prompts.txt) | The 14 prompts in stage order, as cleaned-up summaries rather than a verbatim transcript. |
| Codex | [codex/SurvivorEdge_LLM_Guidance.docx](codex/SurvivorEdge_LLM_Guidance.docx) | Per stage: what was asked, what Codex suggested, how it was checked, and what was chosen. Also the experiment log. |
| Codex | [codex/SurvivorEdge_Complete_Prompt_History.txt](codex/SurvivorEdge_Complete_Prompt_History.txt) | 319 user messages in chronological order, paired with saved Codex replies and progress updates. Original prompt numbering is preserved. Three messages and one aside were omitted, and SSH key details were redacted. |
| Codex | [codex/SurvivorEdge_Prompts_By_Stage.txt](codex/SurvivorEdge_Prompts_By_Stage.txt) | The same prompt and response pairs grouped by pipeline stage or related project work. |

## Stages (Codex)

| Stage | Prompts in `SurvivorEdge_AI_Prompts.txt` | Section in `SurvivorEdge_LLM_Guidance.docx` |
| --- | --- | --- |
| Planning | 1 | |
| Data collection | 2, 3 | 1. Data discovery |
| Integration and cleaning | 4, 5, 11 | 2. Data integration, 3. Cleaning and transformation |
| Modeling | 6, 7 | 4. Feature selection and modeling, Experiment log |
| Evaluation | 8 | 5. Testing and the evaluation metric |
| Simulation and demo | 9, 10, 12, 13 | How I guided the application demo |
| Presentation | 14 | |
