"""Execute a declared single-event Sigma profile using the upstream SQLite backend."""
import re
import sqlite3
from importlib.metadata import version

import yaml
from sigma.backends.sqlite import sqliteBackend
from sigma.collection import SigmaCollection


PROFILE = {'pysigma': '2.1.0', 'pysigma-backend-sqlite': '2.1.1', 'PyYAML': '6.0.3'}


def execute(rule_text, events, columns, *, product, service, numeric_fields=()):
    """Return matching observed IDs. Identity used for scoring is unavailable as a selector."""
    if any(version(name) != pin for name, pin in PROFILE.items()):
        raise RuntimeError(f'Sigma toolchain must match {PROFILE}')
    if not isinstance(rule_text, str) or len(rule_text.encode()) > 32768:
        raise ValueError('Submit one Sigma YAML document up to 32 KiB')
    if not columns or 'row_id' in columns or len(set(columns)) != len(columns) or not all(
        isinstance(field, str) and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', field) for field in columns
    ):
        raise ValueError('Invalid operator schema')
    # No alias expansion in untrusted submissions. The profile has no use for YAML anchors.
    if any(isinstance(token, (yaml.tokens.AnchorToken, yaml.tokens.AliasToken)) for token in yaml.scan(rule_text)):
        raise ValueError('YAML anchors are outside this profile')
    rule = yaml.safe_load(rule_text)
    if not isinstance(rule, dict) or rule.get('logsource') != {'product': product, 'service': service}:
        raise ValueError('Use the specified logsource')
    detection = rule.get('detection')
    if not isinstance(detection, dict) or not isinstance(detection.get('condition'), str):
        raise ValueError('Use one detection condition')
    for name, selector in detection.items():
        if name == 'condition':
            continue
        alternatives = selector if isinstance(selector, list) else [selector]
        if not alternatives or not all(isinstance(item, dict) and item for item in alternatives):
            raise ValueError('Use one or more structured named selectors')
        for item in alternatives:
            for key, value in item.items():
                if not isinstance(key, str):
                    raise ValueError('Selector field must be a string')
                field, *mods = key.split('|')
                numeric = field in numeric_fields and mods in (['gt'], ['gte'], ['lt'], ['lte'])
                if field not in columns or (not numeric and mods not in ([], ['contains'], ['startswith'], ['endswith'])):
                    raise ValueError(f'Unsupported selector {key!r}')
                if numeric and type(value) is not int:
                    raise ValueError('Numeric comparisons require one integer')
                values = value if isinstance(value, list) else [value]
                if not values or not all(type(v) in (str, int, bool) for v in values):
                    raise ValueError('Use string, integer or boolean selector values')
    collection = SigmaCollection.from_yaml(rule_text)
    sql, = sqliteBackend().convert(collection)
    db = sqlite3.connect(':memory:')
    try:
        fields = ['row_id', *columns]
        declared = [f'"{f}"' for f in fields]
        db.execute('CREATE TABLE logs (' + ', '.join(declared) + ', PRIMARY KEY (row_id))')
        if any(not isinstance(row['row_id'], str) or not row['row_id'] for row in events):
            raise ValueError('Missing event identity')
        db.executemany('INSERT INTO logs VALUES (' + ','.join('?' for f in fields) + ')',
                       ([row[f] for f in fields] for row in events))
        db.execute('PRAGMA query_only=ON')
        db.execute('PRAGMA trusted_schema=OFF')
        # Only the compiled SELECT over the public columns is executed. SQLite execute() accepts one statement.
        return {row[0] for row in db.execute(sql)}
    finally:
        db.close()
