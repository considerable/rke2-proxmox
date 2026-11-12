#!/usr/bin/env python3
"""Reject malformed lesson/card data before publishing the Bamboo release."""
import json
from pathlib import Path

root = Path(__file__).resolve().parent.parent
for topic in ('bamboo', 'github-actions'):
    data = json.loads((root / 'apps/tutorials' / topic / 'tutorial.json').read_text())
    assert data['id'] == topic
    assert len(data['sections']) >= 4
    assert len(data['cards']) >= 10
    assert len({c['id'] for c in data['cards']}) == len(data['cards'])
    for section in data['sections']:
        assert all(isinstance(section[k], str) and section[k].strip() for k in ('title', 'body', 'command'))
    for card in data['cards']:
        assert all(isinstance(card[k], str) and card[k].strip() for k in ('id', 'question', 'answer'))
    if topic == 'bamboo':
        for card in data['cards']:
            assert 'Bamboo' in card['answer'] and 'GitHub Actions' in card['answer'], card['id']
print('Dual lessons and cards validated')
