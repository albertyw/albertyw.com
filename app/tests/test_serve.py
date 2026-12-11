import unittest
from unittest.mock import MagicMock, patch
from urllib.parse import urlparse

from app import serve


class PageCase(unittest.TestCase):
    def setUp(self) -> None:
        serve.app.config['TESTING'] = True
        self.app = serve.app.test_client()

    def test_index_load(self) -> None:
        self.page_test('/', b'Albert Wang')

    def test_resume_load(self) -> None:
        self.page_test('/resume', b'Resume')

    def test_projects_load(self) -> None:
        self.page_test('/projects', b'Projects')

    def test_notes_load(self) -> None:
        response = self.app.get('/notes')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.location).path, '/')
        response.close()

    def test_shelf_load(self) -> None:
        self.page_test('/shelf', b'Shelf')

    def test_reference(self) -> None:
        self.page_test('/reference', b'Reference')

    def test_about_load(self) -> None:
        self.page_test('/about', b'Contact')

    def test_robots_load(self) -> None:
        self.page_test('/robots.txt', b'')

    @patch('builtins.open', side_effect=AssertionError('read from disk'))
    def test_text_files_served_from_memory(self, mock_open: MagicMock) -> None:
        self.page_test('/.well-known/security.txt', b'Contact')
        self.page_test('/humans.txt', b'albertyw')
        mock_open.assert_not_called()

    def test_security_load(self) -> None:
        self.page_test('/.well-known/security.txt', b'Contact')

    def test_humans_load(self) -> None:
        self.page_test('/humans.txt', b'albertyw')

    def test_health_load(self) -> None:
        response = self.app.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/json')
        self.assertEqual(response.get_json(), {'status': 'ok'})

    def test_sitemap_load(self) -> None:
        self.page_test('/sitemap.xml', b'xml')

    def test_not_found(self) -> None:
        response = self.app.get('/asdf')
        self.assertEqual(response.status_code, 404)
        self.assertIn(b'Not Found', response.get_data())
        response.close()

    def test_note_load(self) -> None:
        self.page_test('/note/fibonaccoli', b'Romanesco')

    def test_note_capital_load(self) -> None:
        response = self.app.get('/note/Fibonaccoli')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response.location).path, '/note/fibonaccoli')
        response.close()

    def test_note_moved_to_reference(self) -> None:
        response = self.app.get('/note/ca-oak-tree')
        self.assertEqual(response.status_code, 301)
        self.assertEqual(
            urlparse(response.location).path,
            '/reference/ca-oak-tree',
        )
        response.close()

    def test_atom_feed_load(self) -> None:
        self.page_test('/atom.xml', b'xml')

    def test_nonexistent_note_load(self) -> None:
        response = self.app.get('/note/asdf')
        self.assertEqual(response.status_code, 404)
        response.close()

    def page_test(self, path: str, string: bytes) -> None:
        response = self.app.get(path)
        self.assertEqual(response.status_code, 200)
        self.assertIn(string, response.get_data())
        response.close()


class ValidateDebugCase(unittest.TestCase):
    def test_allows_debug_outside_production(self) -> None:
        self.assertTrue(serve.validate_debug('development', True))

    def test_allows_production_without_debug(self) -> None:
        self.assertFalse(serve.validate_debug('production', False))

    def test_rejects_debug_in_production(self) -> None:
        with self.assertRaises(RuntimeError):
            serve.validate_debug('production', True)
