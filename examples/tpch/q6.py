"""Execute exact Q6 over an ordinary wide lineitem Parquet file.

Usage: uv run --no-sync python examples/tpch/q6.py lineitem.parquet
PyArrow is used only to display the Arrow C result; execution stays in Quixote.
"""
import argparse
import datetime as dt
from decimal import Decimal

import pyarrow as pa
import quixote as qe


def q6(session, path):
    scan = session.scan_parquet(path, columns=[
        "l_shipdate", "l_quantity", "l_extendedprice", "l_discount"])
    selected = scan.filter(qe.col("l_shipdate") >= dt.date(1994, 1, 1)).filter(
        qe.col("l_shipdate") < dt.date(1995, 1, 1)).filter(
        qe.col("l_discount") >= Decimal("0.05")).filter(
        qe.col("l_discount") <= Decimal("0.07")).filter(qe.col("l_quantity") < Decimal("24"))
    return selected.select((qe.col("l_extendedprice") * qe.col("l_discount")).sum().alias("revenue"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lineitem")
    parser.add_argument("--cpu-executor", choices=("thread_pool", "tbb"), default="thread_pool")
    args = parser.parse_args()
    with qe.Runtime(cpu_threads=4, io_threads=2, cpu_executor=args.cpu_executor) as runtime, qe.Session(runtime) as session:
        print(pa.table(q6(session, args.lineitem).collect()))
