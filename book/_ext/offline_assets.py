"""Materialize one installed Plotly bundle in ignored build output, offline."""
from pathlib import Path


def write_plotly(app):
    if app.builder.format == 'html':
        from plotly.offline import get_plotlyjs
        target = Path(app.outdir) / '_static' / 'plotly.min.js'
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(get_plotlyjs(), encoding='utf-8')


def deduplicate_scripts(app, pagename, templatename, context, doctree):
    """Keep one copy of identical assets registered by overlapping extensions.

    In the supported Jupyter Book/Sphinx combination, repeated Thebe inline
    declarations otherwise raise a browser SyntaxError (duplicate const).
    Distinct inline script bodies must remain separate.
    """
    unique = []
    seen = set()
    for script in context.get('script_files', []):
        key = ((getattr(script, 'filename', str(script)) or ''), tuple(sorted(getattr(script, 'attributes', {}).items())))
        if key not in seen:
            unique.append(script)
            seen.add(key)
    context['script_files'] = unique


def setup(app):
    app.connect('builder-inited', write_plotly)
    app.add_js_file('plotly.min.js')
    app.connect('html-page-context', deduplicate_scripts, priority=900)
    return {'version': '1', 'parallel_read_safe': True}
