#!/bin/bash

REF=hisat2/example/reference/22_20-21M.fa
SNP=hisat2/example/reference/22_20-21M.snp
SIM=hisat2/hisat2_simulate_reads.py

python $SIM --dna --error-rate 0.2 --num-fragment 100000 $REF /dev/null $SNP reads/var_100
python $SIM --dna --error-rate 0.2 --num-fragment 100000 --snp-prob 0.8 $REF /dev/null $SNP reads/var_80
python $SIM --dna --error-rate 0.2 --num-fragment 100000 --snp-prob 0.5 $REF /dev/null $SNP reads/var_50
python $SIM --dna --error-rate 0.2 --num-fragment 100000 $REF /dev/null /dev/null reads/var_0
