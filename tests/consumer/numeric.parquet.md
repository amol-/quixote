# Native consumer fixture

`numeric.parquet` was written with PyArrow 26.0.0: ZSTD, no dictionary,
data page V2, one row group. Values are `x=[1,null,600,3]`,
`y=[10,20,30,40]`, both nullable int64. The consumer filters `x < 512`
and projects `x+y`, expecting `[11,43]` after runtime teardown.
