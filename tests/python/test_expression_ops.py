"""Strict binary operators across nullable numeric, boolean and date inputs."""
from datetime import date
from decimal import Decimal
import os

import pyarrow as pa
import pytest
import quixote as qe

from runtime_factory import make_runtime


@pytest.mark.parametrize("contexts", [1, 4])
def test_subtraction_and_inequality_with_slices_tails_and_reductions(contexts):
    low, high = -(2**63), 2**63 - 1
    pattern = pa.record_batch({
        "x": pa.array([low, high, 0, None, 7], pa.int64()),
        "y": pa.array([1, -1, low, 5, None], pa.int64()),
        "b": pa.array([True, False, None, True, False]),
        "d": pa.array([-1, 0, 1, None, 2], pa.date32()),
    })
    # A sliced input crosses the 32K morsel boundary and ends on a partial bitmap.
    batch = pa.concat_batches([pattern] * 6555).slice(3)
    with make_runtime(cpu_threads=4, memory_limit="32 MiB") as runtime, qe.Session(
        runtime, query_memory_limit="16 MiB"
    ) as session:
        query = session.from_arrow(batch)
        expressions = [
            (qe.col("x") - qe.col("y")).alias("difference"),
            (10 - qe.col("x")).alias("reverse"),
            (qe.col("x") != qe.col("y")).alias("different"),
            (qe.col("b") != True).alias("flag"),
            (qe.col("d") != date(1970, 1, 1)).alias("day"),
        ]
        projected = query.select(*expressions)
        expected = {
            "difference": ([high, low, low, None, None] * 6555)[3:],
            "reverse": ([low + 10, 11 - 2**63, 10, None, 3] * 6555)[3:],
            "different": ([True, True, True, None, None] * 6555)[3:],
            "flag": ([False, True, None, False, True] * 6555)[3:],
            "day": ([True, False, True, None, True] * 6555)[3:],
        }
        assert pa.table(projected.collect(max_contexts=contexts)).to_pydict() == expected
        with projected.stream(max_contexts=contexts) as stream:
            held = list(stream)
        assert pa.Table.from_batches([pa.record_batch(b) for b in held]).to_pydict() == expected
        summary = query.filter(qe.col("x") != qe.col("y")).select(
            (qe.col("x") - qe.col("y")).count().alias("n"), qe.count_rows().alias("rows")
        ).collect(max_contexts=contexts)
        assert pa.table(summary).to_pydict() == {"n": [19662], "rows": [19662]}


def test_decimal_subtraction_precision_scale_and_cancellation():
    batch = pa.record_batch({"d": pa.array(
        [Decimal("1.23"), Decimal("-2.34"), None, Decimal("0.00")], pa.decimal128(7, 2)
    )})
    with make_runtime() as runtime, qe.Session(runtime) as session:
        query = session.from_arrow(batch)
        projected = query.select(
            (qe.col("d") - Decimal("0.23")).alias("same"),
            (qe.col("d") - Decimal("0.001")).alias("scaled"),
            (Decimal("2.0") - qe.col("d")).alias("reverse"),
            (qe.col("d") != Decimal("1.230")).alias("different"),
        )
        assert projected.schema.fields[0].type == qe.Type.decimal128(8, 2)
        assert projected.schema.fields[1].type == qe.Type.decimal128(9, 3)
        assert pa.table(projected.collect()).to_pydict() == {
            "same": [Decimal("1.00"), Decimal("-2.57"), None, Decimal("-0.23")],
            "scaled": [Decimal("1.229"), Decimal("-2.341"), None, Decimal("-0.001")],
            "reverse": [Decimal("0.77"), Decimal("4.34"), None, Decimal("2.00")],
            "different": [False, True, None, True],
        }
        large = qe.lit(Decimal("18000000000000000000000000000000000000"))
        smaller = qe.lit(Decimal("9000000000000000000000000000000000000.0"))
        answer = query.select((large - smaller).alias("value")).collect()
        assert pa.table(answer).to_pydict() == {"value": [
            Decimal("9000000000000000000000000000000000000.0")
        ] * 4}


def test_checked_subtraction_ignores_null_and_filtered_rows():
    maximum = Decimal("99999999999999999999999999999999999999")
    with make_runtime() as runtime, qe.Session(runtime) as session:
        batch = pa.record_batch({"d": pa.array([maximum, Decimal("1")], pa.decimal128(38, 0)),
                                 "x": [0, 1]})
        query = session.from_arrow(batch)
        with pytest.raises(ValueError, match="overflow"):
            query.select(qe.col("d") - Decimal("-1")).collect()
        result = query.filter(qe.col("x") != 0).select(qe.col("d") - Decimal("-1")).collect()
        assert pa.table(result).column(0).to_pylist() == [Decimal("2")]
        nulls = session.from_arrow(pa.record_batch({
            "d": pa.array([None, None], pa.decimal128(38, 0))}))
        overflow = qe.lit(maximum) - Decimal("-1")
        output = nulls.select(
            (overflow - qe.col("d")).alias("left"),
            (qe.col("d") - overflow).alias("right"),
            (overflow != qe.col("d")).alias("different"),
        ).collect()
        assert pa.table(output).to_pydict() == {
            "left": [None, None], "right": [None, None], "different": [None, None]}
        assert runtime.stats()["working_live_bytes"] == 0
        assert runtime.stats()["active_reserved_bytes"] == 0


def test_binding_rejects_implicit_casts_and_truth_testing():
    with make_runtime() as runtime, qe.Session(runtime) as session:
        query = session.from_arrow(pa.record_batch({"x": [1], "b": [True],
            "d": pa.array([0], pa.date32())}))
        for expression in [qe.col("b") - True, qe.col("d") - date(1970, 1, 1),
                           qe.col("x") - Decimal("1"), qe.col("x") != True]:
            with pytest.raises(TypeError):
                query.select(expression)
        with pytest.raises(TypeError, match="truth value"):
            bool(qe.col("x") != 0)


def test_empty_and_all_null_subtraction():
    with make_runtime() as runtime, qe.Session(runtime) as session:
        for values, expected in [([], []), ([None, None], [None, None])]:
            query = session.from_arrow(pa.record_batch({"x": pa.array(values, pa.int64())}))
            result = query.select((qe.col("x") - 1).alias("x"),
                                  (qe.col("x") != 1).alias("b")).collect()
            assert pa.table(result).to_pydict() == {"x": expected, "b": expected}


def test_subtraction_composes_with_grouping_and_inequality_filter():
    batch = pa.record_batch({"key": [1, 1, 2, 2, None, None],
                             "x": [3, None, 10, 11, 4, 5], "y": [1, 9, 2, None, 4, 6]})
    with make_runtime() as runtime, qe.Session(runtime) as session:
        result = session.from_arrow(batch).filter(qe.col("x") != qe.col("y")).group_by("key").agg(
            (qe.col("x") - qe.col("y")).sum().alias("total"), qe.count_rows().alias("rows")
        ).collect()
    rows = {row["key"]: (row["total"], row["rows"]) for row in pa.table(result).to_pylist()}
    assert rows == {1: (2, 1), 2: (8, 1), None: (-1, 1)}


@pytest.mark.skipif(not os.environ.get("QUIXOTE_TEST_PARQUET"), reason="Parquet component")
def test_parquet_narrow_decimal_subtraction_and_inequality(tmp_path):
    import pyarrow.parquet as pq

    path = tmp_path / "decimals.parquet"
    table = pa.table({"x": pa.array([Decimal("1.23"), None, Decimal("-4.56")], pa.decimal128(7, 2)),
                      "y": pa.array([Decimal("0.123"), Decimal("2.000"), Decimal("-4.560")], pa.decimal128(16, 3))})
    pq.write_table(table, path, compression="zstd", use_dictionary=True)
    with make_runtime() as runtime, qe.Session(runtime) as session:
        query = session.scan_parquet(path).filter(qe.col("x") != qe.col("y")).select(
            (qe.col("x") - qe.col("y")).alias("difference"))
        assert pa.table(query.collect()).to_pydict() == {"difference": [Decimal("1.107")]}
