#!/bin/bash
set -eu

for index in linear graph_half graph_twothirds graph_full; do
  for read in var_0 var_50 var_80 var_100; do
    echo "== $index  $read"
    python score.py reads/${read}.sam alignments/${index}__${read}.sam
  done
done > scores.txt
