Test questions: 38

| System | Hit@1 | Hit@3 | MRR@5 | sec/question |
|---|---|---|---|---|
| 1. Baseline (original settings) | 36.8% | 73.7% | 0.548 | 0.01 |
| 2. Better chunks + bge-small | 47.4% | 76.3% | 0.621 | 0.02 |
| 3. + BM25 hybrid | 55.3% | 86.8% | 0.709 | 0.03 |
| 4. + Reranker | 68.4% | 94.7% | 0.808 | 1.76 |