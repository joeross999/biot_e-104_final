#!/bin/bash
set -eu

SNP=hisat2/example/reference/22_20-21M.snp
REF=hisat2/example/reference/22_20-21M.fa

awk 'NR % 6 < 3' $SNP > half.snp
awk 'NR % 6 < 4' $SNP > twothirds.snp

wc -l $SNP half.snp twothirds.snp

/usr/bin/time -l hisat2-build -p 4 $REF indexes/linear 
/usr/bin/time -l hisat2-build -p 4 --snp $SNP $REF indexes/graph_full
/usr/bin/time -l hisat2-build -p 4 --snp half.snp $REF indexes/graph_half
/usr/bin/time -l hisat2-build -p 4 --snp twothirds.snp $REF indexes/graph_twothirds

du -sh indexes/linear* | tail -1
du -sh indexes/graph_full* | tail -1
du -sh indexes/graph_half* | tail -1
du -sh indexes/graph_twothirds* | tail -1
