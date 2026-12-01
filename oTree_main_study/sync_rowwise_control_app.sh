#!/bin/bash
# Row-by-row version of the price list (separate experiment). rowwise_control is rowwise_emotional with
# ARM = 'Control'. Edit rowwise_emotional, then run this script to update rowwise_control.
cd "$(dirname "$0")"
rm -rf rowwise_control && cp -R rowwise_emotional rowwise_control && rm -rf rowwise_control/__pycache__
sed -i '' "s/^ARM = 'Emotional'$/ARM = 'Control'/; s/^NAME_IN_URL = 'rowwise_emotional'$/NAME_IN_URL = 'rowwise_control'/" rowwise_control/__init__.py
grep -q "^ARM = 'Control'$" rowwise_control/__init__.py && echo "rowwise_control updated from rowwise_emotional"
