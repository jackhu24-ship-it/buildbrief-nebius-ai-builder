import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastapi.testclient import TestClient

from app import app
from src.nebius_client import (
    DEFAULT_BASE_URL,
    DEFAULT_MODEL,
    SUPPORTED_MODELS,
    generate_brief,
    get_model,
    validate_inputs,
)


class TestBuildBriefCore(unittest.TestCase):
    def test_defaults_and_allowlist(self):
        self.assertTrue(DEFAULT_BASE_URL.startswith('https://'))
        self.assertIn('tokenfactory', DEFAULT_BASE_URL)
        self.assertIn(DEFAULT_MODEL, SUPPORTED_MODELS)
        self.assertEqual(get_model('evil/untrusted-model'), DEFAULT_MODEL)
        self.assertEqual(get_model(SUPPORTED_MODELS[1]), SUPPORTED_MODELS[1])

    def test_input_validation(self):
        with self.assertRaises(ValueError):
            validate_inputs('   ')
        with self.assertRaises(ValueError):
            validate_inputs('x' * 2001)
        with self.assertRaises(ValueError):
            validate_inputs('valid idea', 'c' * 601)
        idea, c = validate_inputs('  My app  ', '  free only  ')
        self.assertEqual(idea, 'My app')
        self.assertEqual(c, 'free only')

    def test_mock_mode_brief_sections(self):
        os.environ['MOCK_MODE'] = 'true'
        try:
            out = generate_brief('AI triage copilot', 'solo, $0 budget')
            for sec in ('## MVP', '## User Flow', '## Nebius Integration', '## Risks', '## 3-Min Demo Script', '## Submission Checklist'):
                self.assertIn(sec, out)
        finally:
            os.environ['MOCK_MODE'] = 'false'

    def test_live_mode_fails_closed_without_key(self):
        os.environ['MOCK_MODE'] = 'false'
        old = os.environ.pop('NEBIUS_API_KEY', None)
        try:
            with self.assertRaises(RuntimeError) as ctx:
                generate_brief('Test live fail-closed')
            self.assertIn('NEBIUS_API_KEY', str(ctx.exception))
        finally:
            if old is not None:
                os.environ['NEBIUS_API_KEY'] = old


class TestBuildBriefAPIAndChaos(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health_index_models(self):
        os.environ['MOCK_MODE'] = 'true'
        try:
            r = self.client.get('/health')
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.json()['ok'])
            self.assertEqual(r.json()['models'], len(SUPPORTED_MODELS))

            idx = self.client.get('/')
            self.assertEqual(idx.status_code, 200)
            self.assertIn('BuildBrief', idx.text)

            m = self.client.get('/api/models')
            self.assertEqual(m.status_code, 200)
            self.assertIn(DEFAULT_MODEL, m.json()['models'])
        finally:
            os.environ['MOCK_MODE'] = 'false'

    def test_xss_escaping_on_generate(self):
        os.environ['MOCK_MODE'] = 'true'
        try:
            payload = '<script>alert("xss")</script>'
            r = self.client.post('/generate', data={'idea': payload, 'constraints': '<b>bold</b>'})
            self.assertEqual(r.status_code, 200)
            self.assertNotIn('<script>alert("xss")</script>', r.text)
            self.assertIn('&lt;script&gt;', r.text)
        finally:
            os.environ['MOCK_MODE'] = 'false'

    def test_api_generate_validation_and_mock(self):
        os.environ['MOCK_MODE'] = 'true'
        try:
            bad = self.client.post('/api/generate', json={'idea': ''})
            self.assertEqual(bad.status_code, 400)

            oversize = self.client.post('/api/generate', json={'idea': 'z' * 2500})
            self.assertEqual(oversize.status_code, 400)

            ok = self.client.post('/api/generate', json={'idea': 'Agentic invoice checker', 'constraints': 'no GPU'})
            self.assertEqual(ok.status_code, 200)
            self.assertTrue(ok.json()['ok'])
            self.assertIn('Agentic invoice checker', ok.json()['result'])
        finally:
            os.environ['MOCK_MODE'] = 'false'

    def test_api_generate_live_missing_key(self):
        os.environ['MOCK_MODE'] = 'false'
        old = os.environ.pop('NEBIUS_API_KEY', None)
        try:
            r = self.client.post('/api/generate', json={'idea': 'Should fail closed'})
            self.assertEqual(r.status_code, 400)
            self.assertFalse(r.json()['ok'])
            self.assertIn('NEBIUS_API_KEY', r.json()['error'])
        finally:
            if old is not None:
                os.environ['NEBIUS_API_KEY'] = old


if __name__ == '__main__':
    unittest.main(verbosity=2)
