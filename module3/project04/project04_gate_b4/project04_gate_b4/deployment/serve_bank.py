"""Runs the read-only adapter with private ECS networking."""
import logging
import os
import uvicorn

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    if os.getenv('A4_PRIVATE_ONLY') != 'yes':
        raise SystemExit('A4_PRIVATE_ONLY=yes required')
    uvicorn.run('bank_read.app:app', host='0.0.0.0', port=8765, access_log=False)
