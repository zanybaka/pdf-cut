# pdfcut

Cut PDF by page numbers: keep only the specified pages or, with `-i`, remove the specified ones.

**Install:**
```bash
uv tool install "git+https://github.com/zanybaka/pdf-cut.git"
```

**Usage:**
```bash
pdfcut <input.pdf> <page_spec> <output.pdf>
pdfcut -i <input.pdf> <page_spec> <output.pdf>   # remove specified pages
```

**Examples:**
```bash
pdfcut doc.pdf "1,3,5-7" out.pdf      # only pages 1, 3, 5, 6, 7
pdfcut -i doc.pdf "2,4" out.pdf       # all except 2 and 4
```

Page numbers are 1-based; use commas and `-` for ranges (e.g. `1,3,5-7`).
