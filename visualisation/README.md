# Sentence reader

From the repository root, run

```sh
python -m visualisation "mi klama le zarci .i do stali" -o reader.html
```

Open the new file in a browser. It works offline with JavaScript enabled.
Select a word with a click or with Tab and Enter. Each sentence has its own
selection. A dashed outline groups the words of a tanru. The place markers
come from the dictionary definition. The reader does not infer which words
fill those places. Choose a fresh output path for each run.

To render an existing visitor result in Python, use

```python
from visualisation import render_html

html = render_html(visitor.get_output())
```

This module uses the simplified grammar and its existing word annotations.
It requires no server or extra packages.
