"""Derive controlled broader Parquet inputs from the accepted benchmark file."""
import argparse
import hashlib
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

KINDS = ('nullable_all_valid', 'nullable_every17', 'required_zstd')


def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()

def derive(source, target, kind):
    source, target = Path(source), Path(target)
    if kind not in KINDS:
        raise ValueError('unknown fixture kind')
    table = pq.read_table(source)
    metadata = pq.read_metadata(source)
    columns = list(table.columns)
    if kind == 'nullable_every17':
        indices = pa.array(range(table.num_rows), type=pa.int64())
        remainder = pc.subtract(indices, pc.multiply(pc.divide(indices, 17), 17))
        for name, missing in [('x', 0), ('y', 16)]:
            index = table.schema.get_field_index(name)
            columns[index] = pc.if_else(pc.equal(remainder, missing), None, columns[index])
    schema = pa.schema([
        field.with_nullable(True) if kind != 'required_zstd' and field.name in ('x', 'y') else field
        for field in table.schema], metadata=table.schema.metadata)
    table = pa.Table.from_arrays(columns, schema=schema)
    with target.open('xb') as output:
        pq.write_table(table, output, compression='ZSTD' if kind == 'required_zstd' else 'NONE',
            use_dictionary=False, row_group_size=metadata.row_group(0).num_rows,
            data_page_size=262144, data_page_version='1.0', version='2.6')
    selected = table.filter(pc.less(table['x'], 512))
    total = pc.sum(pc.add(selected['x'], selected['y'])).as_py()
    actual = pq.read_metadata(target)
    return dict(kind=kind, source_sha256=digest(source), fixture_sha256=digest(target),
        pyarrow_version=pa.__version__, rows=table.num_rows, row_groups=actual.num_row_groups,
        row_group_rows=[actual.row_group(i).num_rows for i in range(actual.num_row_groups)],
        fields=[dict(name=field.name, nullable=field.nullable,
            nulls=table.column(i).null_count, codec=actual.row_group(0).column(i).compression,
            encodings=list(actual.row_group(0).column(i).encodings))
            for i, field in enumerate(schema)],
        selected_rows=selected.num_rows, result_rows=1, result_sum=total or 0,
        result_nulls=int(total is None))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    parser.add_argument('--kind', choices=KINDS, required=True)
    args = parser.parse_args()
    print(json.dumps(derive(args.source, args.target, args.kind), indent=2))
