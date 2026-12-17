# SPDX-License-Identifier: MIT
# uv run --no-project --python 3.13 --with quixote-engine==0.5.1 --with pyarrow==26.0.0 --with datafusion==55.0.0 --with substrait-protobuf==0.107.0 examples/substrait/run.py
import pyarrow as pa
import quixote as qe
from datafusion import SessionContext
from datafusion.substrait import Serde

from importer import import_plan


# TODO(EVO-050): Qualify the adapter against a real producer
# Why:
# - The smoke run exercises one filter against a released Quixote wheel.
# Done:
# - Ship an opt-in Python adapter without adding runtime dependencies to the
#   default Quixote install. Keep a runnable install and table-binding example.
# - Compare read, filter, project, and aggregate results with DataFusion using
#   the installed adapter and Quixote in CI.
# Non-Goals:
# - No native plugin loader or DataFusion dependency outside interop checks.
def main() -> None:
    sales = pa.record_batch({"sale_id": [10, 11, 12, 13], "units": [0, 4, None, 7]})
    producer = SessionContext()
    producer.register_record_batches("sales", [[sales]])
    payload = Serde.serialize_bytes("SELECT * FROM sales WHERE units > 0", producer)

    query = import_plan(payload, {"sales": qe.from_arrow(sales)})
    result = query.to_arrow().to_pydict()
    assert result == {"sale_id": [11, 13], "units": [4, 7]}, result
    print(result)


if __name__ == "__main__":
    main()
