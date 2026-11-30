  #!/bin/bash
  set -eu

  for index in linear graph_half graph_twothirds graph_full; do
    for read in var_0 var_50 var_80 var_100; do
      hisat2 -f --no-spliced-alignment -p 4 \
        -x indexes/$index \
        -1 reads/${read}_1.fa -2 reads/${read}_2.fa \
        -S alignments/${index}__${read}.sam \
        2> alignments/${index}__${read}.log
    done
  done
