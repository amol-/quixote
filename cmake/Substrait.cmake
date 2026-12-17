include(FetchContent)

set(protobuf_BUILD_TESTS OFF)
set(protobuf_BUILD_SHARED_LIBS OFF)
set(protobuf_MSVC_STATIC_RUNTIME OFF)
set(protobuf_WITH_ZLIB OFF)
set(protobuf_FORCE_FETCH_DEPENDENCIES ON)
FetchContent_Declare(absl
  URL https://codeload.github.com/abseil/abseil-cpp/tar.gz/refs/tags/20250512.1
  URL_HASH SHA256=9b7a064305e9fd94d124ffa6cc358592eb42b5da588fb4e07d09254aa40086db)
FetchContent_Declare(protobuf
  URL https://codeload.github.com/protocolbuffers/protobuf/tar.gz/refs/tags/v33.5
  URL_HASH SHA256=440848dffa209beb8a04e41cc352762e44f8e91342b2a43aab6af9b30713c2f6)
FetchContent_Declare(substrait_schema
  URL https://codeload.github.com/substrait-io/substrait/tar.gz/refs/tags/v0.85.0
  URL_HASH SHA256=8dedb0cb755e9704773264987b5134a7502798d7ac105881f9b09840ce19a541
  SOURCE_SUBDIR proto)
FetchContent_MakeAvailable(protobuf substrait_schema)
FetchContent_GetProperties(absl SOURCE_DIR bundled_absl_source)

set(schema_root "${substrait_schema_SOURCE_DIR}/proto")
set(generated "${CMAKE_CURRENT_BINARY_DIR}/substrait-generated")
set(protos substrait/type substrait/extensions/extensions substrait/algebra substrait/plan)
set(proto_sources)
set(proto_inputs)
foreach(proto IN LISTS protos)
  list(APPEND proto_inputs "${schema_root}/${proto}.proto")
  list(APPEND proto_sources "${generated}/${proto}.pb.cc" "${generated}/${proto}.pb.h")
endforeach()
add_custom_command(OUTPUT ${proto_sources}
  COMMAND ${CMAKE_COMMAND} -E make_directory "${generated}"
  COMMAND protobuf::protoc --cpp_out=${generated} -I${schema_root}
    -I${protobuf_SOURCE_DIR}/src ${proto_inputs}
  DEPENDS protobuf::protoc ${proto_inputs} VERBATIM)

add_library(quixote_substrait STATIC src/substrait.cc ${proto_sources})
add_library(Quixote::substrait ALIAS quixote_substrait)
set_target_properties(quixote_substrait PROPERTIES EXPORT_NAME substrait)
target_include_directories(quixote_substrait PUBLIC $<BUILD_INTERFACE:${generated}>)
target_link_libraries(quixote_substrait PUBLIC Quixote::core protobuf::libprotobuf)

# Include Protobuf's install components when installing the native SDK.
install(CODE "
  execute_process(COMMAND \"${CMAKE_COMMAND}\" --install \"${protobuf_BINARY_DIR}\"
    --prefix \"\${CMAKE_INSTALL_PREFIX}\" --config \"\${CMAKE_INSTALL_CONFIG_NAME}\"
    COMMAND_ERROR_IS_FATAL ANY)
" COMPONENT Development EXCLUDE_FROM_ALL)
install(TARGETS quixote_substrait EXPORT QuixoteSubstraitTargets
  ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR} COMPONENT Development)
install(EXPORT QuixoteSubstraitTargets NAMESPACE Quixote::
  DESTINATION ${CMAKE_INSTALL_LIBDIR}/cmake/Quixote COMPONENT Development)
install(DIRECTORY "${generated}/substrait" DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
  COMPONENT Development FILES_MATCHING PATTERN "*.pb.h")
function(quixote_substrait_license name path)
  install(FILES "${path}" DESTINATION ${CMAKE_INSTALL_DATADIR}/quixote/licenses
    RENAME ${name}-LICENSE.txt COMPONENT Development)
  if(QUIXOTE_BUILD_PYTHON)
    install(FILES "${path}" DESTINATION quixote/licenses
      RENAME ${name}-LICENSE.txt COMPONENT Python)
  endif()
endfunction()
quixote_substrait_license(substrait "${substrait_schema_SOURCE_DIR}/LICENSE")
quixote_substrait_license(protobuf "${protobuf_SOURCE_DIR}/LICENSE")
if(bundled_absl_source)
  quixote_substrait_license(abseil "${bundled_absl_source}/LICENSE")
endif()
quixote_substrait_license(utf8_range "${protobuf_SOURCE_DIR}/third_party/utf8_range/LICENSE")
