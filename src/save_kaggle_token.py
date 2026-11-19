"""Run manually in a local terminal to save a Kaggle token without displaying it."""

import getpass
import os
from pathlib import Path


def main():
    destination = Path.home() / '.kaggle' / 'access_token'
    if destination.exists():
        raise SystemExit('Token file already exists; it has not been changed.')
    token = getpass.getpass('Paste Kaggle API Token, then press Enter (input hidden): ').strip()
    if not token:
        raise SystemExit('No token entered; nothing saved.')
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    descriptor = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, 'w') as stream:
        stream.write(token + '\n')
    print('Kaggle token saved locally. Return to the chat and reply: 已保存')


if __name__ == '__main__':
    main()
