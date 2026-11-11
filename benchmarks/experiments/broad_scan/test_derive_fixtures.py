from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from derive_fixtures import derive


@pytest.fixture
def source(tmp_path):
    path = tmp_path / 'source.parquet'
    schema = pa.schema([pa.field(name, pa.int64(), nullable=False) for name in ['x', 'y', 'key']])
    pq.write_table(pa.Table.from_arrays([
        pa.array(range(19)), pa.array([2 * i + 1 for i in range(19)]),
        pa.array([7] * 19)], schema=schema), path,
        compression='NONE', use_dictionary=False, row_group_size=8)
    return path


@pytest.mark.parametrize('kind,nullable,codec,expected_sum', [
    ('nullable_all_valid', True, 'UNCOMPRESSED', 532),
    ('nullable_every17', True, 'UNCOMPRESSED', 430),
    ('required_zstd', False, 'ZSTD', 532),
])
def test_derived_file_values_and_physical_layout(source, kind, nullable, codec, expected_sum):
    target = source.with_name(kind + '.parquet')
    manifest = derive(source, target, kind)
    table = pq.read_table(target)
    x, y = list(range(19)), [2 * i + 1 for i in range(19)]
    if kind == 'nullable_every17':
        x[0] = x[17] = None
        y[16] = None
    assert table['x'].to_pylist() == x
    assert table['y'].to_pylist() == y
    assert table['key'].to_pylist() == [7] * 19
    assert table.schema.field('x').nullable == nullable
    assert table.schema.field('y').nullable == nullable
    assert table.schema.field('key').nullable is False
    metadata = pq.read_metadata(target)
    assert [metadata.row_group(i).num_rows for i in range(3)] == [8, 8, 3]
    assert metadata.schema.column(0).max_definition_level == int(nullable)
    for group in range(3):
        for column in range(3):
            chunk = metadata.row_group(group).column(column)
            assert chunk.compression == codec
            assert 'PLAIN' in chunk.encodings
            assert 'RLE_DICTIONARY' not in chunk.encodings
    assert manifest['result_sum'] == expected_sum
    assert manifest['result_rows'] == 1
    assert manifest['selected_rows'] == (17 if kind == 'nullable_every17' else 19)


def test_existing_output_is_preserved(source):
    target = source.with_name('existing.parquet')
    target.write_bytes(b'existing user data')
    with pytest.raises(FileExistsError):
        derive(source, target, 'nullable_all_valid')
    assert target.read_bytes() == b'existing user data'
