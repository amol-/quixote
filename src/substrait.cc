// SPDX-License-Identifier: MIT
#include "quixote/substrait.h"

#include <algorithm>
#include <initializer_list>
#include <vector>

#include "quixote/error.h"
#include "substrait/plan.pb.h"

namespace quixote {
namespace {
[[noreturn]] void Unsupported(std::string what) {
  throw EngineError(ErrorCode::NotImplemented, "Substrait: " + std::move(what));
}

void Only(const google::protobuf::Message& message, std::initializer_list<std::string_view> allowed) {
  const auto* reflection = message.GetReflection();
  if (!reflection->GetUnknownFields(message).empty()) {
    Unsupported("unknown field in " + std::string(message.GetTypeName()));
  }
  std::vector<const google::protobuf::FieldDescriptor*> fields;
  reflection->ListFields(message, &fields);
  for (const auto* field : fields) {
    if (std::find(allowed.begin(), allowed.end(), field->name()) == allowed.end()) {
      Unsupported("unsupported field " + std::string(field->full_name()));
    }
  }
}

void Direct(const ::substrait::RelCommon& common) {
  Only(common, {"direct"});
  Only(common.direct(), {});
}

Query Read(const ::substrait::Rel& rel, const std::function<Query(std::string_view)>& resolve_table) {
  Only(rel, {"read"});
  if (!rel.has_read()) Unsupported("expected a named table read");
  const auto& read = rel.read();
  Only(read, {"common", "base_schema", "named_table"});
  Direct(read.common());
  Only(read.named_table(), {"names"});
  if (read.named_table().names_size() != 1 || read.named_table().names(0).empty()) {
    Unsupported("expected a one-part table name");
  }
  const auto query = resolve_table(read.named_table().names(0));
  const auto& fields = query.schema().fields;
  const auto& base = read.base_schema();
  Only(base, {"names", "struct"});
  Only(base.struct_(), {"types", "nullability"});
  if (base.struct_().nullability() != ::substrait::Type::NULLABILITY_REQUIRED ||
      static_cast<size_t>(base.names_size()) != fields.size() || base.names_size() != base.struct_().types_size()) {
    throw EngineError(ErrorCode::Type, "Substrait: read schema does not match the table");
  }
  for (int i = 0; i < base.names_size(); ++i) {
    const auto& type = base.struct_().types(i);
    Only(type, {"i64"});
    Only(type.i64(), {"nullability"});
    const auto& field = fields[i];
    const auto nullability = field.nullable ? ::substrait::Type::NULLABILITY_NULLABLE
                                           : ::substrait::Type::NULLABILITY_REQUIRED;
    if (!type.has_i64() || type.i64().nullability() != nullability ||
        field.type != Type::Int64 || field.name != base.names(i)) {
      throw EngineError(ErrorCode::Type, "Substrait: read column does not match table column " + field.name);
    }
  }
  return query;
}

Expr Predicate(const ::substrait::Expression& expr, const Schema& schema, uint32_t gt_anchor) {
  Only(expr, {"scalar_function"});
  const auto& call = expr.scalar_function();
  Only(call, {"function_reference", "arguments", "output_type"});
  Only(call.output_type(), {"bool"});
  Only(call.output_type().bool_(), {"nullability"});
  if (!expr.has_scalar_function() || call.function_reference() != gt_anchor ||
      call.arguments_size() != 2 || !call.output_type().has_bool_()) {
    Unsupported("expected gt(column, int64)");
  }
  Only(call.arguments(0), {"value"});
  Only(call.arguments(1), {"value"});
  const auto& left = call.arguments(0).value();
  const auto& right = call.arguments(1).value();
  Only(left, {"selection"});
  Only(right, {"literal"});
  const auto& selection = left.selection();
  const auto& direct = selection.direct_reference();
  Only(selection, {"direct_reference", "root_reference"});
  Only(selection.root_reference(), {});
  Only(direct, {"struct_field"});
  Only(direct.struct_field(), {"field"});
  Only(right.literal(), {"i64"});
  const auto ordinal = direct.struct_field().field();
  if (!selection.has_root_reference() || !direct.has_struct_field() || !right.literal().has_i64()) {
    Unsupported("expected a flat column and an int64 literal");
  }
  if (ordinal < 0 || static_cast<size_t>(ordinal) >= schema.fields.size()) {
    throw EngineError(ErrorCode::Invalid, "Substrait: filter column is out of range");
  }
  const auto& field = schema.fields[ordinal];
  const auto nullability = field.nullable ? ::substrait::Type::NULLABILITY_NULLABLE
                                         : ::substrait::Type::NULLABILITY_REQUIRED;
  if (call.output_type().bool_().nullability() != nullability) {
    throw EngineError(ErrorCode::Type, "Substrait: filter result has inconsistent nullability");
  }
  if (std::count_if(schema.fields.begin(), schema.fields.end(), [&](const Field& column) {
        return column.name == field.name;
      }) != 1) {
    Unsupported("filter column name must be unique");
  }
  return Col(field.name).Greater(Lit(right.literal().i64()));
}

uint32_t GreaterThanAnchor(const ::substrait::Plan& plan) {
  if (plan.extension_urns_size() != 1 || plan.extensions_size() != 1) {
    Unsupported("expected one comparison function declaration");
  }
  const auto& urn = plan.extension_urns(0);
  const auto& decl = plan.extensions(0);
  Only(urn, {"extension_urn_anchor", "urn"});
  Only(decl, {"extension_function"});
  const auto& fn = decl.extension_function();
  Only(fn, {"extension_urn_reference", "function_anchor", "name"});
  if (urn.urn() != "extension:io.substrait:functions_comparison" ||
      fn.extension_urn_reference() != urn.extension_urn_anchor() || fn.name() != "gt:any_any") {
    Unsupported("expected the standard gt:any_any comparison");
  }
  return fn.function_anchor();
}
}  // namespace

Query ImportSubstrait(const ::substrait::Plan& plan, const std::function<Query(std::string_view)>& resolve_table) {
  Only(plan, {"version", "extension_urns", "extensions", "relations"});
  Only(plan.version(), {"major_number", "minor_number", "patch_number", "git_hash", "producer"});
  if (!plan.has_version() || plan.version().major_number() != 0 || plan.version().minor_number() != 85 ||
      plan.version().patch_number() != 0 || plan.relations_size() != 1 || !plan.relations(0).has_root()) {
    Unsupported("expected one Substrait 0.85.0 root");
  }
  Only(plan.relations(0), {"root"});
  const auto& root = plan.relations(0).root();
  Only(root, {"input", "names"});
  const auto& input = root.input();
  Only(input, {"read", "filter"});
  const auto& filter = input.filter();
  Only(filter, {"common", "input", "condition"});
  Direct(filter.common());
  auto query = Read(input.has_filter() ? filter.input() : input, resolve_table);
  if (input.has_filter()) {
    query = query.Filter(Predicate(filter.condition(), query.schema(), GreaterThanAnchor(plan)));
  } else if (plan.extensions_size() || plan.extension_urns_size()) {
    Unsupported("extensions on a read-only plan");
  }
  const auto& fields = query.schema().fields;
  if (static_cast<size_t>(root.names_size()) != fields.size()) Unsupported("expected unchanged root names");
  for (int i = 0; i < root.names_size(); ++i) {
    if (root.names(i) != fields[i].name) Unsupported("expected unchanged root names");
  }
  return query;
}
}  // namespace quixote
