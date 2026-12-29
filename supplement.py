"""Report all hours in the study window and the eight morning combinations."""
from itertools import product
from collections import Counter

from analysis import DOC, TIMES, SOURCE, select, complete, write, data
import numpy as np


def trajectories(matrix):
    records = []
    for matched,chosen in [('matched',select(matrix)),('all_complete',complete(matrix))]:
        differences = matrix[chosen,0,:] - matrix[chosen,1,:]
        for h,series in zip(TIMES,differences.T):
            records.append(dict(
                sample=matched,day_offset=int(h<14),hour_cest=h,n=len(series),
                stadt_at_least_3c_warmer=int((series>=30).sum()),
                airport_at_least_3c_warmer=int((series<=-30).sum()),
                within_1c=int((abs(series)<=10).sum()),stadt_warmer=int((series>0).sum()),
                same=int((series==0).sum()),airport_warmer=int((series<0).sum()),
                median_stadt_minus_airport_c=float(np.median(series))/10,source=SOURCE))
    return records


def patterns(matrix):
    records = []
    for matched,chosen in [('matched',select(matrix)),('all_complete',complete(matrix))]:
        differences = matrix[chosen,0,-3:] - matrix[chosen,1,-3:]
        counts = Counter(tuple(row) for row in (differences>=30))
        for a,b,c in product((0,1),repeat=3):
            records.append(dict(sample=matched,test_06=a,test_07=b,test_08=c,
                                mornings=counts[a,b,c],n=len(differences),source=SOURCE))
    return records


def tables(matrix):
    DOC.mkdir(exist_ok=True)
    write(DOC/'hours.csv',trajectories(matrix))
    write(DOC/'patterns.csv',patterns(matrix))


if __name__=='__main__':
    tables(data())
