#!/usr/bin/env python3
"""Copy the generated templates, in PROV-N and PROV-JSONLD, next to their web pages.

A page is named after its template (FileFiltering.html), a generated file is not (file-filtering.provn).
The figure in the page's Markdown source links the two. The copies take the name of the page, so that
the address of a template, followed by .provn or .jsonld, gives the template itself.

Usage: copy_templates_to_pages.py <generated-templates> <template-pages>
"""
import pathlib, re, shutil, sys

generated, pages = map(pathlib.Path, sys.argv[1:3])
figure = re.compile(r'\]\([^)\s]*/generated-templates/([^)\s]+?)(?:\.qualified(?:-inv)?)?\.svg\)')

errors, templates, updated, without = [], 0, 0, []
for page in sorted(pages.glob('org/**/*.md')):
    sources = set(figure.findall(page.read_text(encoding='utf-8')))
    if not sources:  # composites have no template of their own
        without.append(page.stem)
        continue
    if len(sources) > 1:
        errors.append(f'{page}: figures of several templates: {", ".join(sorted(sources))}')
        continue
    templates += 1
    for extension in ('.provn', '.jsonld'):
        source, copy = generated / (sources.copy().pop() + extension), page.with_suffix(extension)
        if not source.is_file():
            errors.append(f'{page}: no {source}')
        elif not copy.is_file() or copy.read_bytes() != source.read_bytes():
            shutil.copyfile(source, copy)
            updated += 1

print(f'template pages: {templates} templates, {updated} files updated; pages without a template: {", ".join(without) or "none"}')
if errors or not templates:
    sys.exit('\n'.join(errors) or f'no template pages in {pages}')
