# Python & AI Engineering Academy

A practical, university-level yet industry-oriented curriculum that takes a learner
from **Python fundamentals** to the ability to **design, train, evaluate, deploy and
maintain AI systems** — with a particular focus on building AI solutions for
**African markets** (mobile money, agriculture, health, multilingual NLP, low-bandwidth
and low-cost deployment).

> Status: under active daily development. See [PROGRESS.md](PROGRESS.md) for what is
> finished and [ROADMAP.md](ROADMAP.md) for what comes next.

## How the academy is organised

```
modules/
  01-python-foundations/
    README.md                     # module overview
    lesson-01-.../
      lesson.md                   # theory, objectives, worked examples, use cases
      examples.py                 # runnable, heavily commented examples
      exercises.py                # your workspace: function stubs to implement
      solutions.py                # reference solutions
      notebook.ipynb              # interactive version of the lesson
      diagrams/                   # generated visual explanations (PNG)
tests/                            # pytest suites that check exercises/solutions
tools/                            # scripts that build notebooks, diagrams and PDFs
docs/pdf/                         # printable PDF handouts for each lesson
```

Every lesson contains:

1. **Learning objectives** — what you will be able to do afterwards.
2. **Theory** — detailed explanations with mental models.
3. **Practical examples** — runnable Python with comments.
4. **Visual diagrams** — generated from code in `tools/build_diagrams.py`.
5. **Exercises and solutions** — checked automatically by `pytest`.
6. **Real-world use cases** — often drawn from African business contexts.
7. **A PDF handout** — in `docs/pdf/`.

## Getting started

```bash
git clone https://github.com/dieudonne-ai/Python-AI-Engineering-Academy.git
cd Python-AI-Engineering-Academy
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Run a lesson's examples:

```bash
python modules/01-python-foundations/lesson-01-variables-and-types/examples.py
```

Check the reference solutions:

```bash
pytest
```

Check **your own** answers (edit `exercises.py` first):

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l01_variables_and_types.py
```

Lint and format:

```bash
ruff check . && ruff format --check .
```

Rebuild generated material:

```bash
python tools/build_diagrams.py     # PNG diagrams
python tools/build_notebooks.py    # Jupyter notebooks (executed to validate them)
python tools/build_pdfs.py         # PDF handouts
```

## Curriculum at a glance

| Phase | Modules | Outcome |
|-------|---------|---------|
| 1. Programming foundations | Python, data structures, OOP, testing, tooling | Write clean, tested Python |
| 2. Data & mathematics | NumPy, pandas, visualisation, linear algebra, probability, statistics | Analyse real datasets |
| 3. Machine learning | Supervised/unsupervised learning, evaluation, feature engineering | Build and evaluate ML models |
| 4. Deep learning | Neural nets from scratch, PyTorch, CNNs, RNNs, Transformers | Train modern neural networks |
| 5. Generative AI | LLMs, prompting, embeddings, RAG, fine-tuning, agents | Build LLM-powered applications |
| 6. AI engineering | APIs, Docker, MLOps, monitoring, cost, security, responsible AI | Ship and maintain AI in production |
| 7. Capstones | African-market projects end to end | A portfolio of deployed systems |

Full details: [ROADMAP.md](ROADMAP.md).

## Contributing

Lessons follow the template above. Every change must pass `ruff check`,
`ruff format --check` and `pytest` (enforced by CI in `.github/workflows/ci.yml`).
