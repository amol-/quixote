if(NOT DEFINED QUIXOTE_WRITER_COMPOSE_BASELINE)
  return()
endif()

add_library(writer_compose_baseline OBJECT
  ${QUIXOTE_WRITER_COMPOSE_BASELINE}/write.cc
  ${QUIXOTE_WRITER_COMPOSE_BASELINE}/write_metadata.cc
  ${QUIXOTE_WRITER_COMPOSE_BASELINE}/write_delta.cc)
target_include_directories(writer_compose_baseline PRIVATE
  ${QUIXOTE_WRITER_COMPOSE_BASELINE} ${PROJECT_SOURCE_DIR}/src ${PROJECT_SOURCE_DIR}/src/parquet)
target_link_libraries(writer_compose_baseline PRIVATE Quixote::parquet zstd::libzstd_static)
set_target_properties(writer_compose_baseline PROPERTIES EXCLUDE_FROM_ALL TRUE)
set(writer_compose_modes control candidate)
if(DEFINED QUIXOTE_WRITER_COMPOSE_RETAINED)
  list(APPEND writer_compose_modes retained)
endif()
foreach(mode IN LISTS writer_compose_modes)
  if(QUIXOTE_TASK_TRACE)
    set(writer_compose_main ${PROJECT_SOURCE_DIR}/benchmarks/experiments/writer_compose/trace_mixed.cc)
  else()
    set(writer_compose_main ${PROJECT_SOURCE_DIR}/benchmarks/experiments/writer_prepare/mixed.cc)
  endif()
  add_executable(writer_compose_${mode}_mixed
    ${writer_compose_main})
  if(mode STREQUAL "control")
    target_sources(writer_compose_${mode}_mixed PRIVATE $<TARGET_OBJECTS:writer_compose_baseline>)
  elseif(mode STREQUAL "retained")
    add_library(writer_compose_retained OBJECT ${QUIXOTE_WRITER_COMPOSE_RETAINED}/write.cc)
    target_include_directories(writer_compose_retained PRIVATE
      ${QUIXOTE_WRITER_COMPOSE_RETAINED} ${PROJECT_SOURCE_DIR}/src)
    target_link_libraries(writer_compose_retained PRIVATE Quixote::parquet zstd::libzstd_static)
    set_target_properties(writer_compose_retained PROPERTIES EXCLUDE_FROM_ALL TRUE)
    target_sources(writer_compose_${mode}_mixed PRIVATE $<TARGET_OBJECTS:writer_compose_retained>)
  endif()
  set_target_properties(writer_compose_${mode}_mixed PROPERTIES EXCLUDE_FROM_ALL TRUE)
  target_include_directories(writer_compose_${mode}_mixed PRIVATE ${PROJECT_SOURCE_DIR}/src)
  target_link_libraries(writer_compose_${mode}_mixed PRIVATE Quixote::parquet Quixote::arrow
    Quixote::tbb Parquet::parquet_shared ${CMAKE_DL_LIBS})
  if(APPLE)
    target_link_options(writer_compose_${mode}_mixed PRIVATE -Wl,-S)
  else()
    target_link_options(writer_compose_${mode}_mixed PRIVATE -Wl,--strip-debug)
  endif()
endforeach()
