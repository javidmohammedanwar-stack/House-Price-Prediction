import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from src.fetch_data import extract, LOCAL
from src.regression import (COLUMNS, ID, DATE, AGE, DISTANCE, STORES, LAT, LON, TARGET,
                            FEATURES, isolate_inputs, split_months, candidates, metrics,
                            location_overlap, load_data)

def fixture():
    rows = []
    for i in range(12):
        for j in range(5):
            rows.append([i*5+j+1, 2000+i/12, j+2, j*80+30,
                         j, 20+j*.001, 110+j*.001, 20+i*.2+j])
    return pd.DataFrame(rows, columns=COLUMNS)

class RegressionTests(unittest.TestCase):
    def test_feature_allowlist(self):
        df=fixture(); x=isolate_inputs(df)
        self.assertEqual(list(x),FEATURES)
        df[ID]=-1; df[DATE]=9999; df[TARGET]=99999
        pd.testing.assert_frame_equal(x,isolate_inputs(df))

    def test_chronological_partition_no_month_overlap(self):
        df=fixture().sample(frac=1,random_state=7)
        a,b,c=split_months(df)
        self.assertEqual([len(x) for x in (a,b,c)],[40,10,10])
        self.assertLess(a[DATE].max(),b[DATE].min())
        self.assertLess(b[DATE].max(),c[DATE].min())
        self.assertEqual(len(set(a[ID])|set(b[ID])|set(c[ID])),len(df))

    def test_bad_month_count_refused(self):
        with self.assertRaises(ValueError): split_months(fixture().iloc[:10])

    def test_models_fit_and_predict(self):
        a,b,_=split_months(fixture())
        with threadpool_limits(limits=1):
            for model in candidates().values():
                output=model.fit(isolate_inputs(a),a[TARGET]).predict(isolate_inputs(b))
                self.assertEqual(output.shape,(len(b),))
                self.assertTrue(np.isfinite(output).all())

    def test_metrics_known_values(self):
        score=metrics([1,2,3],[2,2,4])
        self.assertAlmostEqual(score["mae"],2/3)
        self.assertAlmostEqual(score["rmse"],(2/3)**.5)
        self.assertAlmostEqual(score["mean_signed_error"],2/3)

    def test_location_overlap(self):
        a,b,_=split_months(fixture())
        self.assertEqual(location_overlap(a,b),len(b))
        b=b.assign(**{LAT:-1})
        self.assertEqual(location_overlap(a,b),0)

    def test_bad_source_refused(self):
        with self.assertRaises(ValueError): extract(b"invalid")
        with TemporaryDirectory() as d:
            p=Path(d)/"fake.xlsx";p.write_bytes(b"invalid")
            with self.assertRaises(ValueError): load_data(p)

    @unittest.skipUnless(LOCAL.is_file(),"Official workbook not present")
    def test_real_dataset_integrity(self):
        frame,_=load_data(LOCAL)
        self.assertEqual(frame.shape,(414,8))
        self.assertEqual([len(b) for b in split_months(frame)],[257,87,70])

if __name__=="__main__":
    unittest.main()
