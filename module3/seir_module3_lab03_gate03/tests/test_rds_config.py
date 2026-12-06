"""Ensure ECS DB settings do not break local Gate 01 DATABASE_URL support."""
import os
import unittest
from unittest.mock import patch
from fastapi import HTTPException
from app import ledger


class TestRdsConfig(unittest.TestCase):
    @patch('app.ledger.psycopg.connect')
    def test_ecs_secret_fields(self, connect):
        with patch.dict(os.environ, {'DB_HOST': 'private-db.local', 'DB_PASSWORD': 'not-a-real-password',
                                     'DB_NAME':'seir_lab03', 'DB_USER':'seir_app'}, clear=True):
            ledger.connection()
        self.assertEqual(connect.call_args.kwargs['host'], 'private-db.local')
        self.assertEqual(connect.call_args.kwargs['sslmode'], 'require')
        self.assertNotIn('DATABASE_URL', connect.call_args.kwargs)

    @patch('app.ledger.psycopg.connect')
    def test_gate01_dsn_unchanged(self, connect):
        with patch.dict(os.environ, {'DATABASE_URL':'postgresql://localhost/example'}, clear=True):
            ledger.connection()
        self.assertEqual(connect.call_args.args[0], 'postgresql://localhost/example')

    def test_missing_config_fails_closed(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(HTTPException) as caught:
                ledger.connection()
        self.assertEqual(caught.exception.status_code, 503)
