"""Backup consistente do SQLite. Execute localmente; nunca publique a cópia."""
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path
import argparse


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--destino', type=Path, default=Path(__file__).resolve().parent.parent / 'backups-transaction-risk')
    args = p.parse_args()
    origem = Path(__file__).resolve().parent / 'transaction_risk.db'
    if not origem.is_file():
        raise SystemExit('Banco não encontrado.')
    args.destino.mkdir(parents=True, exist_ok=True)
    destino = args.destino / ('transaction_risk_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f') + '.db')
    if destino.exists():
        raise SystemExit('Destino já existe.')
    try:
        with closing(sqlite3.connect(origem.as_uri()+'?mode=ro', uri=True, timeout=10)) as fonte, closing(sqlite3.connect(destino)) as copia:
            fonte.backup(copia)
            if copia.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                raise RuntimeError('Falha na verificação da integridade.')
    except Exception:
        destino.unlink(missing_ok=True)
        raise
    print('Backup consistente criado em:', destino)
    print('Guarde em local privado. A cópia inclui dados e sessões.')

if __name__ == '__main__':
    main()
