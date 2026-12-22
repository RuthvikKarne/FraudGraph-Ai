import pathlib
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB = ROOT / 'apps' / 'web'


class WebUiTests(unittest.TestCase):
    def test_accessibility_and_responsive_structure(self):
        html = (WEB / 'index.html').read_text(encoding='utf-8')
        css = (WEB / 'styles.css').read_text(encoding='utf-8')
        self.assertIn('<html lang="en">', html)
        self.assertIn('class="skip-link" href="#main"', html)
        self.assertIn('<main id="main">', html)
        self.assertIn('aria-label="Main navigation"', html)
        self.assertIn('@media(max-width:720px)', css)
        self.assertIn('@media(prefers-reduced-motion:reduce)', css)
        self.assertIn(':focus-visible', css)
        self.assertIn('"Cascadia Code","Cascadia Mono",Consolas,monospace', css)
        self.assertNotIn('@import url(', css)

    def test_api_states_and_demo_limit_are_visible(self):
        html = (WEB / 'index.html').read_text(encoding='utf-8')
        js = (WEB / 'app.js').read_text(encoding='utf-8')
        self.assertIn('No production authentication, live fraud data, or trained model', html)
        self.assertIn("getJson('/api/v1/status')", js)
        self.assertIn("getJson('/api/v1/models')", js)
        self.assertIn("getJson('/api/v1/alerts?limit=25')", js)
        self.assertIn('API unavailable; no state assumed', js)

    def test_individual_workspace_pages_and_navigation(self):
        pages = {name: (WEB / name).read_text(encoding='utf-8') for name in
                 ('investigations.html', 'models.html', 'research.html')}
        self.assertIn('href="investigations.html"', (WEB / 'index.html').read_text(encoding='utf-8'))
        self.assertIn('Case management is not connected', pages['investigations.html'])
        self.assertIn('id="model-rows"', pages['models.html'])
        self.assertIn('id="refresh-models"', pages['models.html'])
        self.assertIn("refreshModels.addEventListener('click'", (WEB / 'app.js').read_text(encoding='utf-8'))
        self.assertIn('../../docs/evidence-graph.md', pages['research.html'])
        for relative in ('evidence-graph.md', 'retrieval-evaluation.md', 'assistant-reports.md', 'agent-workflow.md', 'experiment-readiness.md', 'model-card.md'):
            self.assertTrue((ROOT / 'docs' / relative).exists(), relative)
        self.assertIn("'models.html':'Model registry'", (WEB / 'app.js').read_text(encoding='utf-8'))

    def test_auth_previews_and_synthetic_charts_are_honest(self):
        signin = (WEB / 'signin.html').read_text(encoding='utf-8')
        signup = (WEB / 'signup.html').read_text(encoding='utf-8')
        graphs = (WEB / 'graphs.html').read_text(encoding='utf-8')
        manifest = __import__('json').loads((ROOT / 'data/synthetic/v1/manifest.json').read_text(encoding='utf-8'))
        self.assertIn('disabled>Sign in unavailable', signin)
        self.assertIn('disabled>Create account unavailable', signup)
        for page in (WEB / 'index.html', WEB / 'investigations.html', WEB / 'models.html', WEB / 'research.html', WEB / 'graphs.html'):
            text = page.read_text(encoding='utf-8')
            self.assertIn('href="signin.html"', text, page.name)
            self.assertIn('href="signup.html"', text, page.name)
            self.assertIn('href="graphs.html"', text, page.name)
        self.assertIn('Synthetic demonstration only', graphs)
        self.assertIn('simulated observation step', graphs)
        env_example = (ROOT / '.env.example').read_text(encoding='utf-8')
        self.assertIn('LLM_PROVIDER=none', env_example)
        self.assertIn('GEMINI_API_KEY=', env_example)
        self.assertIn('GROQ_API_KEY=', env_example)

    def test_graph_page_uses_temporal_api_instead_of_split_charts(self):
        page=(WEB/'graphs.html').read_text(encoding='utf-8')
        js=(WEB/'graph.js').read_text(encoding='utf-8')
        self.assertIn('Interactive temporal snapshot',page)
        self.assertIn('id="graph-cutoff"',page)
        self.assertNotIn('chart-grid',page)
        self.assertIn('/api/v1/graphs?cutoff=',js)
        self.assertIn('label unavailable',js)

    def test_model_page_can_load_local_held_out_predictions(self):
        page=(WEB/'models.html').read_text(encoding='utf-8')
        js=(WEB/'models.js').read_text(encoding='utf-8')
        self.assertIn('models.js',page)
        self.assertIn('id="prediction-step"',page)
        self.assertIn('/api/v1/predictions?step=',js)
        self.assertIn('labels withheld',js.lower())
        self.assertIn('human review required',js.lower())


if __name__ == '__main__':
    unittest.main()
