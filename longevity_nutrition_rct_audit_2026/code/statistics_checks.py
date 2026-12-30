"""Optional validation against SciPy. Offline reproduction needs no SciPy installation."""
import math
import random
from scipy import stats
from reproduce_all import exact, means

def main():
    rng=random.Random(10106)
    for _ in range(200):
        n,m=rng.randint(2,300),rng.randint(2,300)
        a,b=rng.randint(0,n),rng.randint(0,m)
        table=[[a,n-a],[b,m-b]]
        calc=exact(a,n,b,m)
        if a+b not in (0,n+m):
            assert math.isclose(calc['fisher'],stats.fisher_exact(table).pvalue,abs_tol=1e-10)
            for k in ('pearson','yates'):
                test=stats.chi2_contingency(table,correction=k=='yates')
                assert math.isclose(calc[k],test.pvalue,abs_tol=1e-10)
        values=(rng.random(),rng.random(),n,rng.random(),rng.random(),m)
        calc=means(*values)
        for k in ('student','welch'):
            test=stats.ttest_ind_from_stats(*values,equal_var=k=='student')
            assert math.isclose(calc[k],test.pvalue,abs_tol=1e-10)
    print('200 seeded comparisons passed.')
if __name__=='__main__': main()
