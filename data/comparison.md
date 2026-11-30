Model llama3.2:latest had 150 total tasks and 150 judged tasks; model qwen2.5:0.5b had 150 total tasks and 150 judged tasks, so the compared runs were the same size and the shared judged set was 150 tasks.
On the 150 shared judged tasks, the correct rate was 128/150 for llama3.2:latest and 82/150 for qwen2.5:0.5b, so llama3.2:latest was higher.
The measured gap (0.306667) is larger than the judge's measured instability: 23 of 150 verdicts moved at least once across the three rubrics, and 6 moved twice, with every answer frozen.
The limit: designed tasks, one rubric, one judge, one machine, one run per model.
On tasks with at least one tool event, the correct rate was 128/148 for llama3.2:latest and 80/114 for qwen2.5:0.5b; on tasks with no tool event, the correct rate was 0/2 for llama3.2:latest and 2/36 for qwen2.5:0.5b.
the correct rate on tasks with no tool event is an upper bound on how much a model can score on this dataset without any grounding, and it is quoted for each model.
both runs were graded by llama3.2:latest, which is also the answering model for the first run.
