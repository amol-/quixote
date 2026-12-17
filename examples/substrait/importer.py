# SPDX-License-Identifier: MIT
from collections.abc import Mapping

import quixote as qe
from google.protobuf.message import Message
from substrait.algebra_pb2 import Expression, ReadRel, Rel
from substrait.plan_pb2 import Plan


def _only_fields(message: Message, *allowed: str) -> None:
    for field, _ in message.ListFields():
        if field.name not in allowed:
            raise NotImplementedError(f"unsupported Substrait field: {field.full_name}")


# TODO(EVO-010): Bind named reads to validated table schemas
# Why:
# - The current read assumes matching int64 columns and an identity projection.
# Done:
# - Match caller-provided tables by name and validate flat field types and nullability.
# - Lower flat read projections in plan order. Verify pruning and missing or mismatched tables.
# Non-Goals:
# - No filesystem paths, remote reads, nested fields, or SQL catalog lookup.
def _read(rel: ReadRel, tables: Mapping[str, qe.Query]) -> qe.Query:
    _only_fields(rel, "base_schema", "named_table", "projection")
    _only_fields(rel.named_table, "names")
    if len(rel.named_table.names) != 1:
        raise NotImplementedError("expected a one-part named table")
    query = tables[rel.named_table.names[0]]
    schema = rel.base_schema
    if (tuple(schema.names) != query.schema.names
            or len(schema.struct.types) != len(query.schema.fields)
            or any(t.WhichOneof("kind") != "i64" or f.type != qe.Type.int64
                   for t, f in zip(schema.struct.types, query.schema.fields))):
        raise NotImplementedError("expected matching int64 columns")
    if rel.HasField("projection"):
        _only_fields(rel.projection, "select")
        items = rel.projection.select.struct_items
        if (tuple(item.field for item in items) != tuple(range(len(schema.names)))
                or any(item.HasField("child") for item in items)):
            raise NotImplementedError("expected an identity read projection")
    return query


# TODO(EVO-020): Bind typed expressions and function references
# Why:
# - The current filter only binds one comparison by its DataFusion function name.
# Done:
# - Resolve function references for the supported producer and verify argument and result types.
# - Support flat ordinal references, int64 and boolean literals, typed nulls, and
#   equality, greater-than, and AND. Check null results against DataFusion.
# Non-Goals:
# - No user-defined functions, nested references, or implicit fallback to SQL.
def _predicate(expr: Expression, schema: qe.Schema, functions: Mapping[int, str]) -> qe.Expr:
    if not expr.HasField("scalar_function"):
        raise NotImplementedError("expected a scalar comparison")
    call = expr.scalar_function
    if (functions.get(call.function_reference) != "gt" or len(call.arguments) != 2
            or call.options or not call.output_type.HasField("bool")):
        raise NotImplementedError("expected gt(column, int64)")
    left, right = (arg.value for arg in call.arguments)
    ref = left.selection
    segment = ref.direct_reference
    field = segment.struct_field
    if (not ref.HasField("root_reference") or not segment.HasField("struct_field")
            or field.HasField("child") or not 0 <= field.field < len(schema.fields)
            or not right.literal.HasField("i64")):
        raise NotImplementedError("expected gt(column, int64)")
    return qe.col(schema.fields[field.field].name) > qe.lit(right.literal.i64)


# TODO(EVO-030): Lower projection and grouped aggregates
# Why:
# - Read and Filter preserve column positions; other relations change them.
# Done:
# - Lower Project and single-grouping-set Aggregate with int64 SUM and COUNT.
# - Verify output ordinals, emit mappings, and root aliases with DataFusion plans.
# Non-Goals:
# - No joins, windows, grouping sets, or new execution operators.
def _relation(rel: Rel, tables: Mapping[str, qe.Query], functions: Mapping[int, str]) -> qe.Query:
    if rel.HasField("read"):
        return _read(rel.read, tables)
    if rel.HasField("filter"):
        _only_fields(rel.filter, "input", "condition")
        query = _relation(rel.filter.input, tables, functions)
        return query.filter(_predicate(rel.filter.condition, query.schema, functions))
    raise NotImplementedError(f"unsupported Substrait relation: {rel.WhichOneof('rel_type')}")


# TODO(EVO-040): Define and enforce the supported binary plan profile
# Why:
# - The entrypoint assumes a small plan from one producer and exposes decoder errors.
# Done:
# - Declare supported plan versions and features. Bound bytes and plan depth.
# - Verify malformed plans, unsupported semantics, and required extensions fail
#   with actionable errors before execution.
# Non-Goals:
# - No generic Substrait conformance, JSON plans, or plan export.
def import_plan(payload: bytes, tables: Mapping[str, qe.Query]) -> qe.Query:
    """Decode a small DataFusion Substrait plan into a lazy Quixote query."""
    plan = Plan.FromString(payload)
    _only_fields(plan, "version", "extensions", "relations")
    if (plan.version.producer != "datafusion"
            or (plan.version.major_number, plan.version.minor_number) != (0, 85)
            or len(plan.relations) != 1 or not plan.relations[0].HasField("root")):
        raise NotImplementedError("expected one DataFusion Substrait 0.85 root")
    functions: dict[int, str] = {}
    for extension in plan.extensions:
        function = extension.extension_function
        if (not extension.HasField("extension_function") or function.extension_urn_reference != 0xFFFFFFFF
                or function.function_anchor in functions):
            raise NotImplementedError("expected unique DataFusion function anchors without URNs")
        functions[function.function_anchor] = function.name
    root = plan.relations[0].root
    query = _relation(root.input, tables, functions)
    if tuple(root.names) != query.schema.names:
        raise NotImplementedError("expected unchanged root column names")
    return query
